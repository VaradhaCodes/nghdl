"""Apply the nghdl port edits to $BASE (a pristine ngspice-45.2 tree with
ghdl/Ngveri model dirs already grafted).

$NGHDL35 points at the extracted old ngspice-35 nghdl-simulator-source tree;
the outitf.c edit lifts the original close_server() code blocks from there so
the port carries them verbatim. Normally driven by make_tarball.sh."""
import os, re, sys

root = os.environ.get('BASE', 'nghdl45')
nghdl35 = os.environ.get('NGHDL35', 'nghdl35/nghdl-simulator-source')
os.chdir(os.path.dirname(os.path.abspath(__file__)))
base = root + '/src/'

# --- icm/GNUmakefile.in ---
p = base + 'xspice/icm/GNUmakefile.in'
s = open(p).read()
s = s.replace('CMDIRS = spice2poly digital analog xtradev xtraevt table tlines',
              'CMDIRS = spice2poly digital analog xtradev xtraevt table tlines ghdl Ngveri')
ngveri_block = '''
# eSim NgVeri: Verilator-built models. Verilator 5 splits the runtime into
# verilated.o + verilated_threads.o (precompiled into srcdir by the eSim
# installers) and emits V<mod>__ALL.a archives, linked --whole-archive below.
ifeq ($(cm),Ngveri)
	cm-objs := \\
		$(cm)/dlmain.o \\
		dstring.o \\
		$(srcdir)/Ngveri/verilated.o \\
		$(srcdir)/Ngveri/verilated_threads.o \\
		$(foreach mod,$(modlst), \\
			$(cm)/$(mod)/V$(mod)__ALL.a \\
			$(cm)/$(mod)/sim_main_$(mod).o \\
			$(cm)/$(mod)/cfunc.o \\
			$(cm)/$(mod)/ifspec.o \\
		)
endif
'''
anchor = 'cm-deps := \\'
assert anchor in s, 'anchor missing'
s = s.replace(anchor, ngveri_block + '\n' + anchor, 1)
old_link = ('$(cm)/$(cm).cm : $(cm-objs)\n\t$(CC) $(CFLAGS) $(EXTRA_CFLAGS) '
            '$(VIS_CFLAGS) $(LDFLAGS) $^ $(LIBS) -o $@')
new_link = ('$(cm)/$(cm).cm : $(cm-objs)\n\t$(CC) $(CFLAGS) $(EXTRA_CFLAGS) '
            '$(VIS_CFLAGS) $(LDFLAGS) -Wl,--whole-archive $^ '
            '-Wl,--no-whole-archive $(LIBS) -o $@')
assert old_link in s, 'link rule missing'
s = s.replace(old_link, new_link)
open(p, 'w', newline='\n').write(s)
print('GNUmakefile.in ok')

# --- icm/makedefs.in ---
p = base + 'xspice/icm/makedefs.in'
s = open(p).read()
old = 'LIBS = -lm\n'
assert old in s, 'LIBS line missing'
new = '''LIBS = -lm -ldl -lstdc++

# eSim/nghdl: MinGW/MSYS builds need Winsock for the ghdlserver socket client
# and have no libdl.
ISMINGW = $(shell uname | grep -c "MINGW64")
ifeq ($(ISMINGW), 1)
  LIBS = -lm -lstdc++ -lws2_32
endif

ISMINGW = $(shell uname | grep -c "MINGW32")
ifeq ($(ISMINGW), 1)
  LIBS = -lm -lstdc++ -lws2_32
endif

ISMINGW = $(shell uname | grep -c "MSYS")
ifeq ($(ISMINGW), 1)
  LIBS = -lm -lstdc++ -lws2_32
endif
'''
s = s.replace(old, new, 1)
open(p, 'w', newline='\n').write(s)
print('makedefs.in ok')

# --- spinit.in ---
p = base + 'spinit.in'
s = open(p).read()
old = '@XSPICEINIT@ codemodel @pkglibdir@/tlines.cm\n'
assert old in s, 'tlines line missing'
s = s.replace(old, old + '@XSPICEINIT@ codemodel @pkglibdir@/ghdl.cm\n'
              '@XSPICEINIT@ codemodel @pkglibdir@/Ngveri.cm\n', 1)
open(p, 'w', newline='\n').write(s)
print('spinit.in ok')

# --- outitf.c ---
old = open(nghdl35 + '/src/frontend/outitf.c').read()
m = re.search(r'(/\*05\.June\.2020.*?#endif\n)\n#include "ngspice/cpdefs\.h"',
              old, re.S)
assert m, 'win includes block'
win_includes = m.group(1)
m = re.search(r'(/\* 10\.Mar\.2017 - RM.*?#endif\n)\n(extern char \*spice_analysis_get_name)',
              old, re.S)
assert m, 'posix includes block'
posix_includes = m.group(1)
m = re.search(r'(\n/\* 28\.May\.2020 - RP, BM - Closing the GHDL server.*?\n\tremove\(ip_filename\);\n\}\n)',
              old, re.S)
assert m, 'close_server fn'
close_server = m.group(1)

hdr = '''/**************************************************************************
 * eSim/NGHDL additions (ported from the nghdl ngspice-35 fork onto 45.2):
 * a close_server() client that tells every ghdlserver test bench to exit
 * when a plot/file run ends (fileEnd/plotEnd), reading IP:port pairs from
 * NGHDL_COMMON_IP_<pid>.txt. Windows uses Winsock, Linux BSD sockets.
 **************************************************************************/

'''

p = base + 'frontend/outitf.c'
s = open(p).read()
anchor = '#include "ngspice/ngspice.h"\n'
assert anchor in s
s = s.replace(anchor, anchor + '\n' + hdr + win_includes + '\n', 1)
anchor = 'extern char *spice_analysis_get_name(int index);'
assert anchor in s
s = s.replace(anchor, posix_includes + '\n' + anchor, 1)
anchor = '/* The two "begin plot" routines share all their internals... */'
assert anchor in s
s = s.replace(anchor, close_server + '\n' + anchor, 1)
anchor = '''static void
fileEnd(runDesc *run)
{
    if (run->fp != stdout) {'''
assert anchor in s
s = s.replace(anchor, '''static void
fileEnd(runDesc *run)
{
    /* eSim/NGHDL: force any orphan ghdlserver test benches to exit. */
    close_server();

    if (run->fp != stdout) {''', 1)
anchor = '''static void
plotEnd(runDesc *run)
{
    fprintf(stdout, "\\nNo. of Data Rows : %d\\n", run->pointCount);
}'''
assert anchor in s
s = s.replace(anchor, '''static void
plotEnd(runDesc *run)
{
    /* eSim/NGHDL: force any orphan ghdlserver test benches to exit. */
    close_server();

    fprintf(stdout, "\\nNo. of Data Rows : %d\\n", run->pointCount);
}''', 1)
open(p, 'w', newline='\n').write(s)
print('outitf.c ok')
