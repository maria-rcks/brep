/* Stands in for the original, so that calls handed to it can be counted. Build with -DTOOL='"grep"',
   install as /usr/bin/TOOL, and keep the original as /usr/bin/TOOL.real. */
#include <unistd.h>
#include <stdlib.h>
#include <fcntl.h>
#include <string.h>
#include <stdio.h>
int main(int c,char**v){char*l=getenv("BT_LOG");if(l&&*l){int f=open(l,O_WRONLY|O_CREAT|O_APPEND,0666);write(f,"x\n",2);close(f);unsetenv("BT_LOG");}
char p[300];snprintf(p,300,"/usr/bin/%s.real",TOOL);execv(p,v);return 126;}
