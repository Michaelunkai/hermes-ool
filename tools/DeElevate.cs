using System;
using System.Diagnostics;
using System.Runtime.InteropServices;
using System.Text;
// Runs a command unelevated (medium integrity, explorer token) in the SAME console.
// Usage: DeElevate.exe <program> [args...]  Exit code = child exit code.
class DeElevate {
 [DllImport("kernel32.dll", SetLastError=true)] static extern IntPtr OpenProcess(uint a, bool i, int pid);
 [DllImport("advapi32.dll", SetLastError=true)] static extern bool OpenProcessToken(IntPtr p, uint access, out IntPtr token);
 [DllImport("advapi32.dll", SetLastError=true)] static extern bool DuplicateTokenEx(IntPtr t, uint access, IntPtr attr, int level, int type, out IntPtr dup);
 [DllImport("advapi32.dll", SetLastError=true, CharSet=CharSet.Unicode)] static extern bool CreateProcessWithTokenW(IntPtr token, uint logonFlags, string app, StringBuilder cmd, uint flags, IntPtr env, string dir, ref STARTUPINFO si, out PROCESS_INFORMATION pi);
 [DllImport("kernel32.dll", SetLastError=true)] static extern uint WaitForSingleObject(IntPtr h, uint ms);
 [DllImport("kernel32.dll", SetLastError=true)] static extern bool GetExitCodeProcess(IntPtr h, out uint code);
 [DllImport("kernel32.dll")] static extern bool CloseHandle(IntPtr h);
 [DllImport("kernel32.dll")] static extern bool SetConsoleCtrlHandler(IntPtr handler, bool add);
 [DllImport("kernel32.dll")] static extern IntPtr GetStdHandle(int n);
 [StructLayout(LayoutKind.Sequential, CharSet=CharSet.Unicode)] struct STARTUPINFO { public int cb; public string lpReserved, lpDesktop, lpTitle; public int dwX, dwY, dwXSize, dwYSize, dwXCountChars, dwYCountChars, dwFillAttribute, dwFlags; public short wShowWindow, cbReserved2; public IntPtr lpReserved2, hStdInput, hStdOutput, hStdError; }
 [StructLayout(LayoutKind.Sequential)] struct PROCESS_INFORMATION { public IntPtr hProcess, hThread; public int dwProcessId, dwThreadId; }
 static string Quote(string s) { if (s.Length>0 && s.IndexOfAny(new char[]{' ','\t','"'} )<0) return s; return "\"" + s.Replace("\\","\\\\").Replace("\"","\\\"") + "\""; }
 static int Main(string[] args) {
  if (args.Length==0) { Console.Error.WriteLine("DeElevate: no program"); return 2; }
  int session = Process.GetCurrentProcess().SessionId; IntPtr token = IntPtr.Zero;
  foreach (Process p in Process.GetProcessesByName("explorer")) {
   try { if (p.SessionId!=session) continue; IntPtr hp = OpenProcess(0x0400, false, p.Id); if (hp==IntPtr.Zero) continue;
    if (OpenProcessToken(hp, 0x0002, out token)) { CloseHandle(hp); break; } CloseHandle(hp);
   } catch { }
  }
  if (token==IntPtr.Zero) { Console.Error.WriteLine("DeElevate: explorer token not found"); return 3; }
  IntPtr dup; if (!DuplicateTokenEx(token, 0xF01FF, IntPtr.Zero, 2, 1, out dup)) { Console.Error.WriteLine("DeElevate: DuplicateTokenEx " + Marshal.GetLastWin32Error()); return 4; }
  StringBuilder cmd = new StringBuilder(); for (int i=0;i<args.Length;i++) { if (i>0) cmd.Append(' '); cmd.Append(Quote(args[i])); }
  STARTUPINFO si = new STARTUPINFO(); si.cb = Marshal.SizeOf(si); si.dwFlags = 0x101; si.wShowWindow = 0; // SW_HIDE: never a visible new window si.hStdInput = GetStdHandle(-10); si.hStdOutput = GetStdHandle(-11); si.hStdError = GetStdHandle(-12);
  PROCESS_INFORMATION pi;
  // flags 0 + inherit handles: child shares this console (same terminal window)
  if (!CreateProcessWithTokenW(dup, 0, null, cmd, 0, IntPtr.Zero, Environment.CurrentDirectory, ref si, out pi)) {
   Console.Error.WriteLine("DeElevate: CreateProcessWithTokenW " + Marshal.GetLastWin32Error()); return 5; }
  SetConsoleCtrlHandler(IntPtr.Zero, true); // ignore Ctrl+C here; child in same console receives it
  WaitForSingleObject(pi.hProcess, 0xFFFFFFFF);
  uint code; GetExitCodeProcess(pi.hProcess, out code);
  CloseHandle(pi.hThread); CloseHandle(pi.hProcess); CloseHandle(dup); CloseHandle(token);
  return (int)code;
 }
}
