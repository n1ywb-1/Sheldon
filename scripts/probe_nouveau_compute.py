#!/usr/bin/python3

import ctypes
import ctypes.util
import os
import sys


def ptr(value):
    return ctypes.cast(value, ctypes.c_void_p)


egl = ctypes.CDLL(ctypes.util.find_library("EGL"))
gles = ctypes.CDLL(ctypes.util.find_library("GLESv2"))

EGL_DEFAULT_DISPLAY = ptr(None)
EGL_NO_SURFACE = 0
EGL_NO_CONTEXT = 0
EGL_OPENGL_ES_API = 0x30A0
EGL_CONTEXT_MAJOR_VERSION = 0x3098
EGL_CONTEXT_MINOR_VERSION = 0x30FB
EGL_RED_SIZE = 0x3024
EGL_GREEN_SIZE = 0x3023
EGL_BLUE_SIZE = 0x3022
EGL_ALPHA_SIZE = 0x3021
EGL_RENDERABLE_TYPE = 0x3040
EGL_SURFACE_TYPE = 0x3033
EGL_PBUFFER_BIT = 0x0001
EGL_OPENGL_ES3_BIT = 0x0040
EGL_NONE = 0x3038
EGL_PLATFORM_DEVICE_EXT = 0x313F
EGL_DRM_RENDER_NODE_NAME_EXT = 0x3375

GL_COMPUTE_SHADER = 0x91B9
GL_SHADER_STORAGE_BUFFER = 0x90D2
GL_DYNAMIC_DRAW = 0x88E9
GL_MAP_READ_BIT = 0x0001
GL_ALL_BARRIER_BITS = 0xFFFFFFFF
GL_RENDERER = 0x1F01


egl.eglGetDisplay.argtypes = [ctypes.c_void_p]
egl.eglGetDisplay.restype = ctypes.c_void_p
egl.eglInitialize.argtypes = [ctypes.c_void_p, ctypes.POINTER(ctypes.c_int),
                              ctypes.POINTER(ctypes.c_int)]
egl.eglInitialize.restype = ctypes.c_uint
egl.eglBindAPI.argtypes = [ctypes.c_uint]
egl.eglBindAPI.restype = ctypes.c_uint
egl.eglChooseConfig.argtypes = [ctypes.c_void_p, ctypes.POINTER(ctypes.c_int),
                                ctypes.POINTER(ctypes.c_void_p), ctypes.c_int,
                                ctypes.POINTER(ctypes.c_int)]
egl.eglChooseConfig.restype = ctypes.c_uint
egl.eglCreatePbufferSurface.argtypes = [ctypes.c_void_p,
                                        ctypes.c_void_p,
                                        ctypes.POINTER(ctypes.c_int)]
egl.eglCreatePbufferSurface.restype = ctypes.c_void_p
egl.eglCreateContext.argtypes = [ctypes.c_void_p, ctypes.c_void_p,
                                 ctypes.c_void_p,
                                 ctypes.POINTER(ctypes.c_int)]
egl.eglCreateContext.restype = ctypes.c_void_p
egl.eglMakeCurrent.argtypes = [ctypes.c_void_p, ctypes.c_void_p,
                               ctypes.c_void_p, ctypes.c_void_p]
egl.eglMakeCurrent.restype = ctypes.c_uint

egl.eglGetProcAddress.argtypes = [ctypes.c_char_p]
egl.eglGetProcAddress.restype = ctypes.c_void_p

query_devices_ext = egl.eglGetProcAddress(b"eglQueryDevicesEXT")
query_device_string_ext = egl.eglGetProcAddress(b"eglQueryDeviceStringEXT")
get_platform_display_ext = egl.eglGetProcAddress(b"eglGetPlatformDisplayEXT")

devices = None
render_node = None
if query_devices_ext and query_device_string_ext and get_platform_display_ext:
    query_devices_ext = ctypes.CFUNCTYPE(ctypes.c_uint, ctypes.c_int,
                                         ctypes.POINTER(ctypes.c_void_p),
                                         ctypes.POINTER(ctypes.c_int))(query_devices_ext)
    query_device_string_ext = ctypes.CFUNCTYPE(ctypes.c_char_p,
                                               ctypes.c_void_p,
                                               ctypes.c_int)(query_device_string_ext)
    get_platform_display_ext = ctypes.CFUNCTYPE(ctypes.c_void_p,
                                                ctypes.c_uint,
                                                ctypes.c_void_p,
                                                ctypes.c_void_p)(get_platform_display_ext)

    count = ctypes.c_int()
    if not query_devices_ext(0, None, ctypes.byref(count)):
        print("eglQueryDevicesEXT count failed")
        sys.exit(1)
    device_array = (ctypes.c_void_p * count.value)()
    if not query_devices_ext(count.value, device_array,
                             ctypes.byref(count)):
        print("eglQueryDevicesEXT enumeration failed")
        sys.exit(1)

    candidates = []
    for index, device in enumerate(device_array):
        node = query_device_string_ext(device, EGL_DRM_RENDER_NODE_NAME_EXT)
        name = node.decode(errors="replace") if node else "unknown"
        candidates.append((index, device, name))
        print("EGL device %d: %s" % (index, name))

    if not candidates:
        print("No EGL platform devices found")
        sys.exit(2)

    _, selected_device, render_node = candidates[0]
    display = get_platform_display_ext(EGL_PLATFORM_DEVICE_EXT,
                                       selected_device, None)
else:
    print("EGL platform/device extensions unavailable")
    sys.exit(2)

major = ctypes.c_int()
minor = ctypes.c_int()
if not egl.eglInitialize(display, ctypes.byref(major), ctypes.byref(minor)):
    print("eglInitialize failed")
    sys.exit(1)
if not egl.eglBindAPI(EGL_OPENGL_ES_API):
    print("eglBindAPI failed")
    sys.exit(1)

config_attributes = (ctypes.c_int * 12)(
    EGL_RENDERABLE_TYPE, EGL_OPENGL_ES3_BIT,
    EGL_SURFACE_TYPE, EGL_PBUFFER_BIT,
    EGL_RED_SIZE, 8,
    EGL_GREEN_SIZE, 8,
    EGL_BLUE_SIZE, 8,
    EGL_NONE, EGL_NONE,
)
config = ctypes.c_void_p()
config_count = ctypes.c_int()
if not egl.eglChooseConfig(display, config_attributes,
                           ctypes.byref(config), 1,
                           ctypes.byref(config_count)):
    print("eglChooseConfig failed")
    sys.exit(1)

pbuffer_attributes = (ctypes.c_int * 5)(0x3057, 16, 0x3056, 16, EGL_NONE)
surface = egl.eglCreatePbufferSurface(display, config, pbuffer_attributes)
if not surface:
    print("eglCreatePbufferSurface failed")
    sys.exit(1)

context_attributes = (ctypes.c_int * 5)(
    EGL_CONTEXT_MAJOR_VERSION, 3,
    EGL_CONTEXT_MINOR_VERSION, 1,
    EGL_NONE,
)
context = egl.eglCreateContext(display, config, EGL_NO_CONTEXT,
                               context_attributes)
if not context:
    print("eglCreateContext failed")
    sys.exit(1)
if not egl.eglMakeCurrent(display, surface, surface, context):
    print("eglMakeCurrent failed")
    sys.exit(1)

gl = gles
gl.glGetString.argtypes = [ctypes.c_uint]
gl.glGetString.restype = ctypes.c_char_p
renderer = gl.glGetString(GL_RENDERER)
if renderer:
    renderer = renderer.decode(errors="replace")
print("GL renderer: %s" % renderer)


def gl_func(name, restype, argtypes):
    function = gl_func_cache.get(name)
    if function is None:
        address = egl.eglGetProcAddress(name.encode())
        if not address:
            raise RuntimeError("OpenGL ES function unavailable: " + name)
        function = ctypes.CFUNCTYPE(restype, *argtypes)(address)
        gl_func_cache[name] = function
    return function


gl_func_cache = {}

glCreateShader = gl_func("glCreateShader", ctypes.c_uint,
                         [ctypes.c_uint])
glShaderSource = gl_func("glShaderSource", None,
                         [ctypes.c_uint, ctypes.c_int,
                          ctypes.POINTER(ctypes.c_char_p),
                          ctypes.POINTER(ctypes.c_int)])
glCompileShader = gl_func("glCompileShader", None, [ctypes.c_uint])
glGetShaderiv = gl_func("glGetShaderiv", None,
                        [ctypes.c_uint, ctypes.c_uint,
                         ctypes.POINTER(ctypes.c_int)])
glGetShaderInfoLog = gl_func("glGetShaderInfoLog", None,
                             [ctypes.c_uint, ctypes.c_int,
                              ctypes.POINTER(ctypes.c_int),
                              ctypes.c_char_p])
glCreateProgram = gl_func("glCreateProgram", ctypes.c_uint, [])
glAttachShader = gl_func("glAttachShader", None,
                         [ctypes.c_uint, ctypes.c_uint])
glLinkProgram = gl_func("glLinkProgram", None, [ctypes.c_uint])
glGetProgramiv = gl_func("glGetProgramiv", None,
                         [ctypes.c_uint, ctypes.c_uint,
                          ctypes.POINTER(ctypes.c_int)])
glUseProgram = gl_func("glUseProgram", None, [ctypes.c_uint])
glGenBuffers = gl_func("glGenBuffers", None,
                       [ctypes.c_int, ctypes.POINTER(ctypes.c_uint)])
glBindBuffer = gl_func("glBindBuffer", None,
                       [ctypes.c_uint, ctypes.c_uint])
glBufferData = gl_func("glBufferData", None,
                       [ctypes.c_uint, ctypes.c_ssize_t,
                        ctypes.c_void_p, ctypes.c_uint])
glBindBufferBase = gl_func("glBindBufferBase", None,
                           [ctypes.c_uint, ctypes.c_uint,
                            ctypes.c_uint])
glDispatchCompute = gl_func("glDispatchCompute", None,
                            [ctypes.c_uint, ctypes.c_uint,
                             ctypes.c_uint])
glMemoryBarrier = gl_func("glMemoryBarrier", None, [ctypes.c_uint])
glGetBufferSubData = gl_func("glGetBufferSubData", None,
                             [ctypes.c_uint, ctypes.c_ssize_t,
                              ctypes.c_ssize_t, ctypes.c_void_p])
glBufferSubData = gl_func("glBufferSubData", None,
                          [ctypes.c_uint, ctypes.c_ssize_t,
                           ctypes.c_ssize_t, ctypes.c_void_p])
glFinish = gl_func("glFinish", None, [])
glGetError = gl_func("glGetError", ctypes.c_uint, [])
glDeleteBuffers = gl_func("glDeleteBuffers", None,
                          [ctypes.c_int,
                           ctypes.POINTER(ctypes.c_uint)])

compute_source = (
    b"#version 310 es\n"
    b"layout(local_size_x=64) in;\n"
    b"layout(std430, binding=0) buffer Data {\n"
    b"    float values[];\n"
    b"};\n"
    b"void main() {\n"
    b"    uint i = gl_GlobalInvocationID.x;\n"
    b"    if (i < uint(1024)) {\n"
    b"        values[i] = values[i] * 3.0 + 7.0;\n"
    b"    }\n"
    b"}\n"
)

shader = glCreateShader(GL_COMPUTE_SHADER)
source_pointer = ctypes.c_char_p(compute_source)
length = ctypes.c_int(len(compute_source))
glShaderSource(shader, 1, ctypes.pointer(source_pointer),
               ctypes.pointer(length))
glCompileShader(shader)
compile_status = ctypes.c_int()
glGetShaderiv(shader, 0x8B81, ctypes.byref(compile_status))
if not compile_status.value:
    log = ctypes.create_string_buffer(4096)
    glGetShaderInfoLog(shader, len(log), None, log)
    print("Shader compile failed:")
    print(log.value.decode(errors="replace"))
    sys.exit(1)

program = glCreateProgram()
glAttachShader(program, shader)
glLinkProgram(program)
link_status = ctypes.c_int()
glGetProgramiv(program, 0x8B82, ctypes.byref(link_status))
if not link_status.value:
    print("Shader link failed")
    sys.exit(1)

count = 1024
values = (ctypes.c_float * count)(*([float(i) for i in range(count)]))
buffer = ctypes.c_uint()
glGenBuffers(1, ctypes.byref(buffer))
while glGetError() != 0:
    pass
glBindBuffer(GL_SHADER_STORAGE_BUFFER, buffer)
print("GL error after bind: 0x%08X" % glGetError())
glBufferData(GL_SHADER_STORAGE_BUFFER, count * ctypes.sizeof(ctypes.c_float),
             ctypes.cast(ctypes.addressof(values), ctypes.c_void_p),
             GL_DYNAMIC_DRAW)
print("GL error after bufferData: 0x%08X" % glGetError())
glBufferSubData(GL_SHADER_STORAGE_BUFFER, 0,
                count * ctypes.sizeof(ctypes.c_float),
                ctypes.cast(ctypes.addressof(values), ctypes.c_void_p))
print("GL error after bufferSubData: 0x%08X" % glGetError())
glBindBufferBase(GL_SHADER_STORAGE_BUFFER, 0, buffer)
print("GL error after bindBase: 0x%08X" % glGetError())
before = (ctypes.c_float * count)()
glGetBufferSubData(GL_SHADER_STORAGE_BUFFER, 0,
                   count * ctypes.sizeof(ctypes.c_float), before)
print("Before dispatch first 16: " + " ".join("%.1f" % before[i] for i in range(16)))
glUseProgram(program)
glDispatchCompute((count + 63) // 64, 1, 1)
print("GL error after dispatch only: 0x%08X" % glGetError())
glMemoryBarrier(GL_ALL_BARRIER_BITS)
print("GL error after memory barrier: 0x%08X" % glGetError())
glFinish()
print("GL error after finish: 0x%08X" % glGetError())

result = (ctypes.c_float * count)()
glGetBufferSubData(GL_SHADER_STORAGE_BUFFER, 0,
                   count * ctypes.sizeof(ctypes.c_float), result)

mismatches = []
max_error = 0.0
print("First 16 readback values:")
print(" ".join("%.1f" % result[i] for i in range(16)))
for i in range(count):
    expected = i * 3.0 + 7.0
    error = abs(result[i] - expected)
    max_error = max(max_error, error)
    if error > 1e-5:
        mismatches.append((i, expected, result[i]))
        if len(mismatches) >= 10:
            break

print("Compute elements: %d" % count)
print("Max absolute error: %.8f" % max_error)
print("Mismatches: %d" % len(mismatches))
print("Render node: %s" % render_node)
print("Status: PASS" if not mismatches else "Status: FAIL")

glDeleteBuffers(1, ctypes.byref(buffer))
