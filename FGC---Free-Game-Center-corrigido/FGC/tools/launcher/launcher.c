// Launcher do FGC: liga o servidor em segundo plano (sem janela de CMD) e abre o site em janela propria.
#define UNICODE
#define _UNICODE
#define WIN32_LEAN_AND_MEAN
#include <winsock2.h>
#include <windows.h>
#include <shellapi.h>
#include <stdarg.h>
#include <stdio.h>
#include <stdlib.h>
#include <wchar.h>

static wchar_t raiz[1024];
static DWORD t0_global;

static void registrar(const wchar_t *texto, long valor) {  // grava um log simples (fgc_launcher.log)
    wchar_t arq[1100];
    wcscpy(arq, raiz); wcscat(arq, L"\\fgc_launcher.log");
    FILE *f = _wfopen(arq, L"a");
    if (!f) return;
    fwprintf(f, L"%ls %ld\n", texto, valor);
    fclose(f);
}

static void juntar(wchar_t *dest, int n, ...) {
    va_list ap; va_start(ap, n); dest[0] = 0;
    for (int i = 0; i < n; i++) wcscat(dest, va_arg(ap, const wchar_t *));
    va_end(ap);
}

static long executar(const wchar_t *linha, int oculto, int esperar, HANDLE *proc) {
    wchar_t *cmd = _wcsdup(linha);
    STARTUPINFOW si; PROCESS_INFORMATION pi;
    ZeroMemory(&si, sizeof(si)); si.cb = sizeof(si);
    ZeroMemory(&pi, sizeof(pi));
    BOOL ok = CreateProcessW(NULL, cmd, NULL, NULL, FALSE, oculto ? CREATE_NO_WINDOW : 0, NULL, raiz, &si, &pi);
    free(cmd);
    if (!ok) { registrar(L"CreateProcess falhou, erro", (long)GetLastError()); return -1; }
    DWORD codigo = 0;
    CloseHandle(pi.hThread);
    if (esperar) {
        WaitForSingleObject(pi.hProcess, INFINITE);
        GetExitCodeProcess(pi.hProcess, &codigo);
        CloseHandle(pi.hProcess);
    } else if (proc) {
        *proc = pi.hProcess;
    } else {
        CloseHandle(pi.hProcess);
    }
    return (long)codigo;
}

static int existe_arquivo(const wchar_t *sufixo) {
    wchar_t p[2048];
    juntar(p, 2, raiz, sufixo);
    return GetFileAttributesW(p) != INVALID_FILE_ATTRIBUTES;
}

static int python_ok(void) {  // Python portatil e Flask instalados? (so confere os arquivos: bem mais rapido)
    return existe_arquivo(L"\\python\\python.exe") && existe_arquivo(L"\\python\\Lib\\site-packages\\flask\\__init__.py");
}

static int esperar_servidor(int tentativas) {  // espera o site responder em 127.0.0.1:5000
    WSADATA w;
    if (WSAStartup(MAKEWORD(2, 2), &w) != 0) return 0;
    int ok = 0;
    for (int i = 0; i < tentativas && !ok; i++) {
        SOCKET s = socket(AF_INET, SOCK_STREAM, IPPROTO_TCP);
        if (s != INVALID_SOCKET) {
            struct sockaddr_in a; ZeroMemory(&a, sizeof(a));
            a.sin_family = AF_INET; a.sin_port = htons(5000); a.sin_addr.s_addr = inet_addr("127.0.0.1");
            if (connect(s, (struct sockaddr *)&a, sizeof(a)) == 0) ok = 1;
            closesocket(s);
        }
        if (!ok) Sleep(250);
    }
    WSACleanup();
    return ok;
}

static int achar_navegador(wchar_t *saida) {  // Edge (ja vem no Windows) ou Chrome
    const wchar_t *vars[] = { L"ProgramFiles(x86)", L"ProgramFiles", L"ProgramFiles", L"ProgramFiles(x86)", L"LocalAppData" };
    const wchar_t *rels[] = { L"\\Microsoft\\Edge\\Application\\msedge.exe", L"\\Microsoft\\Edge\\Application\\msedge.exe",
                              L"\\Google\\Chrome\\Application\\chrome.exe", L"\\Google\\Chrome\\Application\\chrome.exe",
                              L"\\Google\\Chrome\\Application\\chrome.exe" };
    for (int i = 0; i < 5; i++) {
        wchar_t base[1024];
        DWORD n = GetEnvironmentVariableW(vars[i], base, 1024);
        if (n == 0 || n >= 1024) continue;
        juntar(saida, 2, base, rels[i]);
        if (GetFileAttributesW(saida) != INVALID_FILE_ATTRIBUTES) return 1;
    }
    return 0;
}

int WINAPI wWinMain(HINSTANCE inst, HINSTANCE prev, LPWSTR args, int show) {
    GetModuleFileNameW(NULL, raiz, 1024);
    t0_global = GetTickCount();
    wchar_t *barra = wcsrchr(raiz, L'\\');
    if (barra) *barra = 0;
    wchar_t cmd[4096], nav[2048];

    // 1) garante o Python portatil com Flask (so precisa de internet na primeira vez)
    if (!python_ok()) {
        MessageBoxW(NULL, L"Primeira vez neste pendrive: vou preparar o Python portátil.\n\nÉ preciso internet. Uma janela de texto vai aparecer e fechar sozinha; pode levar alguns minutos.",
                    L"FGC", MB_OK | MB_ICONINFORMATION);
        juntar(cmd, 3, L"powershell.exe -NoProfile -ExecutionPolicy Bypass -File \"", raiz, L"\\tools\\instalar_python.ps1\"");
        executar(cmd, 0, 1, NULL);
        if (!python_ok()) {
            MessageBoxW(NULL, L"Não foi possível preparar o Python (sem internet ou rede bloqueada?).\n\nVeja o arquivo fgc_instalacao.log nesta pasta.",
                        L"FGC", MB_OK | MB_ICONERROR);
            return 1;
        }
    }

    // 3) liga o servidor sem janela
    SetEnvironmentVariableW(L"FGC_SEM_NAVEGADOR", L"1");
    juntar(cmd, 5, L"\"", raiz, L"\\python\\python.exe\" \"", raiz, L"\\app.py\"");
    HANDLE servidor = NULL;
    int ja_rodando = esperar_servidor(1);  // ja existe um FGC respondendo? (nao inicia outro)
    if (ja_rodando) registrar(L"porta 5000 ja respondendo: reaproveitando o servidor existente", 0);
    if (!ja_rodando && (executar(cmd, 1, 0, &servidor) < 0 || !servidor)) {
        MessageBoxW(NULL, L"Não foi possível iniciar o servidor do FGC.\n\nVeja o arquivo fgc_launcher.log nesta pasta.", L"FGC", MB_OK | MB_ICONERROR);
        return 1;
    }
    HANDLE job = servidor ? CreateJobObjectW(NULL, NULL) : NULL;  // se o launcher for encerrado, o servidor cai junto
    if (job) {
        JOBOBJECT_EXTENDED_LIMIT_INFORMATION info; ZeroMemory(&info, sizeof(info));
        info.BasicLimitInformation.LimitFlags = JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE;
        SetInformationJobObject(job, JobObjectExtendedLimitInformation, &info, sizeof(info));
        AssignProcessToJobObject(job, servidor);
    }
    if (!esperar_servidor(480)) {
        registrar(L"servidor nao respondeu", 0);
        MessageBoxW(NULL, L"O FGC não respondeu a tempo.\n\nVeja o arquivo fgc_launcher.log nesta pasta.", L"FGC", MB_OK | MB_ICONERROR);
        if (servidor) TerminateProcess(servidor, 1);
        return 1;
    }

    registrar(L"servidor respondeu apos (ms):", (long)(GetTickCount() - t0_global));
    // 4) abre o site em janela propria (sem abas nem barra de endereco)
    int aberto = 0;
    if (achar_navegador(nav)) {
        wchar_t perfil[1100];
        juntar(perfil, 2, raiz, L"\\perfil_app");
        juntar(cmd, 5, L"\"", nav, L"\" --app=http://127.0.0.1:5000 --user-data-dir=\"", perfil,
               L"\" --no-first-run --no-default-browser-check --disable-extensions --disable-sync --window-size=1280,820");
        DWORD t0 = GetTickCount();
        long r = executar(cmd, 0, 1, NULL);   // espera ate a janela ser fechada
        if (r >= 0) aberto = (GetTickCount() - t0 > 3000) ? 1 : 2;
    }
    if (aberto != 1) {  // sem Edge/Chrome (ou o navegador passou o comando adiante): usa o navegador padrao
        if (aberto == 0) ShellExecuteW(NULL, L"open", L"http://127.0.0.1:5000", NULL, NULL, SW_SHOWNORMAL);
        MessageBoxW(NULL, L"O FGC está aberto.\n\nClique em OK quando terminar para encerrar o sistema.", L"FGC", MB_OK | MB_ICONINFORMATION);
    }

    // 5) janela fechada: encerra o servidor
    if (servidor) { TerminateProcess(servidor, 0); CloseHandle(servidor); }
    return 0;
}
