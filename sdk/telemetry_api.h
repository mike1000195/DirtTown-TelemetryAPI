// Telemetry API for Dirt Town: add a panel of your own from a code mod.
// A panel is a web page (or a file it uses) that the Telemetry API serves next to its data, so the page can read
// "/api/v1/stream" directly and the player needs no extra setting.
//
//   path    starts with "/panels/", letters, digits, - _ . and /, at most 63 characters. First come, first served.
//   title   shown on http://127.0.0.1:8156. Use "" for a file that is only part of a page.
//   type    for example "text/html; charset=utf-8" or "image/png"
//   data    must stay in memory for as long as the game runs (a resource or a constant does)
//
// Call it from a thread of your own, not from DllMain: your mod may load before the Telemetry API.
// Returns 1 when added, 0 when the Telemetry API is missing, off, full (32), or the path is taken or not allowed.
#pragma once
#include <windows.h>
typedef int (*TelemetryAddPageFn)(const char* path, const char* title, const char* type, const void* data, size_t bytes);
static int TelemetryAddPage(const char* path, const char* title, const char* type, const void* data, size_t bytes) {
    for (int i = 0; i < 100; i++) {                       // up to 10 seconds for the other mod to load
        HMODULE m = GetModuleHandleW(L"telemetry_api.dll");
        TelemetryAddPageFn add = m ? (TelemetryAddPageFn)(void*)GetProcAddress(m, "TelemetryAddPage") : 0;
        if (add && add(path, title, type, data, bytes)) return 1;
        Sleep(100);
    }
    return 0;
}
