/* Read visible Templot5 windows in the disposable Wine desktop.
 * No argument lists top-level windows. A handle selects a window and
 * its visible controls. Rows contain tab-separated UTF-8 fields.
 */
#include <windows.h>
#include <limits.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static DWORD process_id(HWND window)
{
    DWORD pid = 0;
    GetWindowThreadProcessId(window, &pid);
    return pid;
}

static BOOL templot_window(HWND window)
{
    if (!IsWindowVisible(window) || GetAncestor(window, GA_ROOT) != window)
        return FALSE;
    HANDLE process = OpenProcess(PROCESS_QUERY_LIMITED_INFORMATION, FALSE,
                                 process_id(window));
    if (!process) return FALSE;
    WCHAR path[MAX_PATH];
    DWORD size = ARRAYSIZE(path);
    BOOL found = QueryFullProcessImageNameW(process, 0, path, &size);
    CloseHandle(process);
    if (!found) return FALSE;
    WCHAR *name = path + size;
    while (name > path && name[-1] != '\\' && name[-1] != '/') --name;
    return lstrcmpiW(name, L"templot_5.exe") == 0;
}

static void field(WCHAR *text)
{
    char utf8[4096];
    for (WCHAR *p = text; *p; ++p)
        if (*p < 32 || *p == 0x85 || *p == 0x2028 || *p == 0x2029) *p = ' ';
    putchar('\t');
    if (WideCharToMultiByte(CP_UTF8, 0, text, -1, utf8, sizeof utf8, NULL, NULL))
        fputs(utf8, stdout);
}

static BOOL CALLBACK describe(HWND window, LPARAM data)
{
    HWND root = (HWND)data;
    RECT rect;
    if (!IsWindowVisible(window) || process_id(window) != process_id(root) ||
        !GetWindowRect(window, &rect)) return TRUE;
    WCHAR type[256] = {0}, label[1024] = {0};
    GetClassNameW(window, type, ARRAYSIZE(type));
    if (window == root)
        GetWindowTextW(window, label, ARRAYSIZE(label));
    else
        SendMessageTimeoutW(window, WM_GETTEXT, ARRAYSIZE(label), (LPARAM)label,
                            SMTO_ABORTIFHUNG | SMTO_BLOCK, 100, NULL);
    label[ARRAYSIZE(label) - 1] = 0;
    printf("%lu\t%d\t%d\t%d\t%d\t%d", (unsigned long)window,
           !!IsWindowEnabled(window), (int)rect.left, (int)rect.top,
           (int)rect.right, (int)rect.bottom);
    field(type);
    field(label);
    putchar('\n');
    return TRUE;
}

static BOOL CALLBACK inspect(HWND window, LPARAM unused)
{
    if (templot_window(window))
        describe(window, (LPARAM)window);
    return TRUE;
}

static unsigned int number(const char *arg)
{
    if (!*arg || arg[strspn(arg, "0123456789")]) exit(2);
    unsigned long value = strtoul(arg, NULL, 10);
    if (value > UINT_MAX) exit(2);
    return value;
}

int main(int argc, char **argv)
{
    if (argc == 1) return EnumWindows(inspect, 0) ? 0 : 1;
    HWND root = (HWND)(ULONG_PTR)number(argv[1]);
    if (!templot_window(root)) return 2;
    describe(root, (LPARAM)root);
    EnumChildWindows(root, describe, (LPARAM)root);
    return 0;
}
