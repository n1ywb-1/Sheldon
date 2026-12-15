#include <EGL/egl.h>
#include <EGL/eglext.h>
#include <GLES3/gl31.h>

#include <math.h>
#include <stdio.h>
#include <stdlib.h>

static void egl_check(const char *where) {
    EGLint error = eglGetError();
    if (error != EGL_SUCCESS) {
        fprintf(stderr, "EGL error at %s: 0x%04x\n", where, error);
        exit(2);
    }
}

static void gl_check(const char *where) {
    GLenum error = glGetError();
    if (error != GL_NO_ERROR) {
        fprintf(stderr, "GL error at %s: 0x%04x\n", where, error);
        exit(3);
    }
}

static GLuint compile_shader(const char *source) {
    GLint status = GL_FALSE;
    GLuint shader = glCreateShader(GL_COMPUTE_SHADER);
    glShaderSource(shader, 1, &source, NULL);
    glCompileShader(shader);
    glGetShaderiv(shader, GL_COMPILE_STATUS, &status);
    if (status != GL_TRUE) {
        char log[4096] = {0};
        glGetShaderInfoLog(shader, sizeof(log), NULL, log);
        fprintf(stderr, "Shader compile failed:\n%s\n", log);
        exit(4);
    }
    gl_check("compile_shader");
    return shader;
}

int main(void) {
    setvbuf(stdout, NULL, _IONBF, 0);
    const EGLint config_attribs[] = {
        EGL_RENDERABLE_TYPE, EGL_OPENGL_ES3_BIT,
        EGL_SURFACE_TYPE, EGL_PBUFFER_BIT,
        EGL_RED_SIZE, 8,
        EGL_GREEN_SIZE, 8,
        EGL_BLUE_SIZE, 8,
        EGL_NONE
    };
    const EGLint pbuffer_attribs[] = { EGL_WIDTH, 16, EGL_HEIGHT, 16, EGL_NONE };
    const EGLint context_attribs[] = {
        EGL_CONTEXT_MAJOR_VERSION, 3,
        EGL_CONTEXT_MINOR_VERSION, 1,
        EGL_NONE
    };

    EGLDisplay display = eglGetDisplay(EGL_DEFAULT_DISPLAY);
    egl_check("eglGetDisplay");
    if (display == EGL_NO_DISPLAY) {
        fprintf(stderr, "No EGL display\n");
        return 2;
    }

    EGLint major = 0;
    EGLint minor = 0;
    if (!eglInitialize(display, &major, &minor)) {
        egl_check("eglInitialize");
        return 2;
    }
    if (!eglBindAPI(EGL_OPENGL_ES_API)) {
        egl_check("eglBindAPI");
        return 2;
    }

    EGLConfig config = NULL;
    EGLint config_count = 0;
    if (!eglChooseConfig(display, config_attribs, &config, 1, &config_count) ||
        config_count != 1) {
        egl_check("eglChooseConfig");
        return 2;
    }

    EGLSurface surface =
        eglCreatePbufferSurface(display, config, pbuffer_attribs);
    egl_check("eglCreatePbufferSurface");
    EGLContext context =
        eglCreateContext(display, config, EGL_NO_CONTEXT, context_attribs);
    egl_check("eglCreateContext");
    if (!eglMakeCurrent(display, surface, surface, context)) {
        egl_check("eglMakeCurrent");
        return 2;
    }

    printf("Renderer: %s\n", (const char *)glGetString(GL_RENDERER));
    printf("GL: %s\n", (const char *)glGetString(GL_VERSION));
    gl_check("context creation");

    const char *source =
        "#version 310 es\n"
        "layout(local_size_x=64) in;\n"
        "layout(std430, binding=0) buffer Data {\n"
        "    float values[];\n"
        "};\n"
        "void main() {\n"
        "    uint i = gl_GlobalInvocationID.x;\n"
        "    if (i < 1024u) {\n"
        "        values[i] = values[i] * 3.0 + 7.0;\n"
        "    }\n"
        "}\n";

    GLuint shader = compile_shader(source);
    GLuint program = glCreateProgram();
    glAttachShader(program, shader);
    glLinkProgram(program);
    GLint status = GL_FALSE;
    glGetProgramiv(program, GL_LINK_STATUS, &status);
    if (status != GL_TRUE) {
        char log[4096] = {0};
        glGetProgramInfoLog(program, sizeof(log), NULL, log);
        fprintf(stderr, "Shader link failed:\n%s\n", log);
        return 5;
    }
    gl_check("link");

    enum { COUNT = 1024 };
    float *values = calloc(COUNT, sizeof(*values));
    if (!values) {
        return 6;
    }
    for (int i = 0; i < COUNT; i++) {
        values[i] = (float)i;
    }

    GLuint buffer = 0;
    glGenBuffers(1, &buffer);
    glBindBuffer(GL_SHADER_STORAGE_BUFFER, buffer);
    gl_check("bind");
    glBufferData(GL_SHADER_STORAGE_BUFFER,
                 COUNT * sizeof(*values),
                 values, GL_DYNAMIC_DRAW);
    gl_check("bufferData");

    float *before =
        (float *)glMapBufferRange(GL_SHADER_STORAGE_BUFFER,
                                  0, COUNT * sizeof(*before),
                                  GL_MAP_READ_BIT);
    gl_check("before readback");
    printf("Before: ");
    for (int i = 0; i < 16; i++) {
        printf("%.1f ", before[i]);
    }
    printf("\n");
    glUnmapBuffer(GL_SHADER_STORAGE_BUFFER);
    gl_check("before unmap");

    glBindBufferBase(GL_SHADER_STORAGE_BUFFER, 0, buffer);
    gl_check("bindBase");
    glUseProgram(program);
    gl_check("useProgram");
    glDispatchCompute((COUNT + 63) / 64, 1, 1);
    GLenum dispatch_error = glGetError();
    printf("Dispatch GL error: 0x%04x\n", dispatch_error);
    glMemoryBarrier(GL_ALL_BARRIER_BITS);
    glFinish();

    float *result =
        (float *)glMapBufferRange(GL_SHADER_STORAGE_BUFFER,
                                  0, COUNT * sizeof(*result),
                                  GL_MAP_READ_BIT);
    gl_check("after readback");

    double max_error = 0.0;
    int mismatches = 0;
    for (int i = 0; i < COUNT; i++) {
        double expected = (double)i * 3.0 + 7.0;
        double error = fabs((double)result[i] - expected);
        if (error > 1e-5) {
            mismatches++;
        }
        if (error > max_error) {
            max_error = error;
        }
    }

    printf("Compute elements: %d\n", COUNT);
    printf("Max absolute error: %.8f\n", max_error);
    printf("Mismatches: %d\n", mismatches);
    printf("Status: %s\n", mismatches == 0 ? "PASS" : "FAIL");
    glUnmapBuffer(GL_SHADER_STORAGE_BUFFER);
    gl_check("after unmap");

    glDeleteBuffers(1, &buffer);
    glDeleteProgram(program);
    glDeleteShader(shader);
    eglMakeCurrent(display, EGL_NO_SURFACE, EGL_NO_SURFACE, EGL_NO_CONTEXT);
    eglDestroyContext(display, context);
    eglDestroySurface(display, surface);
    eglTerminate(display);

    free(values);
    return mismatches == 0 ? 0 : 1;
}
