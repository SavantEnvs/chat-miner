/* Mayhem needs an ELF cmd:, and the chat-miner harnesses are Atheris (Python) scripts. This launcher is that ELF:
 * it execs the venv's python3 on the harness named by -DHARNESS, passing the libFuzzer arguments through. */
#include <stdio.h>
#include <unistd.h>

#ifndef HARNESS
#error "compile with -DHARNESS=\"/mayhem/mayhem/fuzz_x.py\""
#endif

int main(int argc, char **argv) {
  char *args[argc + 2];
  args[0] = "/opt/toolchains/python/venv/bin/python3";
  args[1] = HARNESS;
  for (int i = 1; i < argc; i++) args[i + 1] = argv[i];
  args[argc + 1] = NULL;
  execv(args[0], args);
  perror("execv python3");
  return 127;
}
