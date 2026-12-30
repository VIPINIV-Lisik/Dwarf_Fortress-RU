/* Read an isolated SDL dummy game's own framebuffer for localization QA.
 * A Lua C function returning no values needs no Lua library or callbacks.
 * No interface to the desktop, to input devices, or to other applications. */
#include <stdio.h>
#include <string.h>

typedef struct lua_State lua_State;
typedef struct SDL_Window SDL_Window;
typedef struct SDL_Renderer SDL_Renderer;
typedef struct SDL_Texture SDL_Texture;
typedef struct SDL_Surface SDL_Surface;
typedef struct SDL_Rect SDL_Rect;
typedef unsigned int Uint32;
typedef struct SDL_DisplayMode {
    Uint32 format;
    int w, h, refresh_rate;
    void *driverdata;
} SDL_DisplayMode;

__declspec(dllimport) const char *SDL_GetCurrentVideoDriver(void);
__declspec(dllimport) SDL_Window *SDL_GetWindowFromID(Uint32);
__declspec(dllimport) int SDL_GetWindowDisplayIndex(SDL_Window *);
__declspec(dllimport) int SDL_GetDesktopDisplayMode(int, SDL_DisplayMode *);
__declspec(dllimport) void SDL_GetWindowSize(SDL_Window *, int *, int *);
__declspec(dllimport) SDL_Surface *SDL_GetWindowSurface(SDL_Window *);
__declspec(dllimport) SDL_Renderer *SDL_GetRenderer(SDL_Window *);
__declspec(dllimport) SDL_Texture *SDL_GetRenderTarget(SDL_Renderer *);
__declspec(dllimport) int SDL_GetRendererOutputSize(SDL_Renderer *, int *, int *);
__declspec(dllimport) int SDL_RenderReadPixels(SDL_Renderer *, const SDL_Rect *, Uint32, void *, int);
__declspec(dllimport) Uint32 SDL_MasksToPixelFormatEnum(int, Uint32, Uint32, Uint32, Uint32);
__declspec(dllimport) SDL_Surface *SDL_CreateRGBSurfaceFrom(void *, int, int, int, int, Uint32, Uint32, Uint32, Uint32);
__declspec(dllimport) void SDL_FreeSurface(SDL_Surface *);
__declspec(dllimport) int IMG_SavePNG(SDL_Surface *, const char *);
__declspec(dllimport) const char *SDL_GetError(void);

static int target(int w, int h) {
    return (w == 1920 && h == 1080) || (w == 2560 && h == 1440);
}

static SDL_Surface *renderer_frame(SDL_Renderer *r, int w, int h) {
    static unsigned char pixels[2560 * 1440 * 3];
    int outw = 0, outh = 0;
    Uint32 format = SDL_MasksToPixelFormatEnum(24, 255, 65280, 16711680, 0);
    if (!format || SDL_GetRenderTarget(r) || SDL_GetRendererOutputSize(r, &outw, &outh) < 0 ||
        outw != w || outh != h || !target(w, h)) return NULL;
    if (SDL_RenderReadPixels(r, NULL, format, pixels, w * 3) < 0) return NULL;
    return SDL_CreateRGBSurfaceFrom(pixels, w, h, 24, w * 3, 255, 65280, 16711680, 0);
}

__declspec(dllexport) int export_game_frame(lua_State *lua) {
    const char *driver = SDL_GetCurrentVideoDriver();
    FILE *log = NULL;
    (void)lua;
    if (!driver || strcmp(driver, "dummy") || fopen_s(&log, "qa/frames.txt", "a")) return 0;
    for (Uint32 i = 1; i <= 16; ++i) {
        int w = 0, h = 0;
        SDL_Window *window = SDL_GetWindowFromID(i);
        if (!window) continue;
        SDL_GetWindowSize(window, &w, &h);
        if (!target(w, h)) continue;
        SDL_DisplayMode desktop = {0};
        int display = SDL_GetWindowDisplayIndex(window);
        if (display >= 0 && SDL_GetDesktopDisplayMode(display, &desktop) == 0) {
            fprintf(log, "desktop %d %d\n", desktop.w, desktop.h);
        }
        SDL_Renderer *r = SDL_GetRenderer(window);
        SDL_Surface *surface = r ? renderer_frame(r, w, h) : SDL_GetWindowSurface(window);
        int result = surface ? IMG_SavePNG(surface, "qa/pending.png") : -1;
        fprintf(log, "%u %d %d %s %d %s\n", i, w, h, r ? "renderer" : "surface",
                result, result == 0 ? "" : SDL_GetError());
        if (r && surface) SDL_FreeSurface(surface);
        if (!result) { fclose(log); return 0; }
    }
    fputs("No compatible visible game buffer\n", log);
    fclose(log);
    return 0;
}
