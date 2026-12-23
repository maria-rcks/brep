/* time RUNS COMMAND... : runs commands in turn, reading their output through a pipe, and prints the
   median, 90th percentile and slowest in milliseconds. A command starting with sh: runs in bash. */
#define _GNU_SOURCE
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <spawn.h>
#include <fcntl.h>
#include <sys/wait.h>
#include <time.h>
#include <unistd.h>
extern char **environ;
static double now(){struct timespec t;clock_gettime(CLOCK_MONOTONIC,&t);return t.tv_sec*1e3+t.tv_nsec/1e6;}
static int cmp(const void*a,const void*b){double x=*(double*)a,y=*(double*)b;return x<y?-1:x>y;}
int main(int c,char**v){int n=atoi(v[1]),k=c-2;double*t=malloc(sizeof(double)*n*k);
 posix_spawn_file_actions_t fa;posix_spawn_file_actions_init(&fa);
 posix_spawn_file_actions_addopen(&fa,2,"/dev/null",O_WRONLY,0);posix_spawn_file_actions_addopen(&fa,0,"/dev/null",O_RDONLY,0);
 char*av[64][128];
 for(int i=0;i<k;i++){char*s=strdup(v[i+2]);int a=0;char*sh=getenv("ABSH")?getenv("ABSH"):"bash";
  if(!strncmp(s,"sh:",3)){av[i][0]=sh;av[i][1]="-c";av[i][2]=s+3;av[i][3]=0;}
  else{for(char*p=strtok(s," ");p&&a<126;p=strtok(0," "))av[i][a++]=p;av[i][a]=0;}}
 for(int r=0;r<n;r++)for(int j=0;j<k;j++){int i=(j+r)%k;pid_t p;int st,pp[2];static char bf[1<<17];if(pipe(pp))return 1;fcntl(pp[0],F_SETFD,1);posix_spawn_file_actions_t f2;posix_spawn_file_actions_init(&f2);posix_spawn_file_actions_adddup2(&f2,pp[1],1);posix_spawn_file_actions_addclose(&f2,pp[1]);posix_spawn_file_actions_addopen(&f2,2,"/dev/null",O_WRONLY,0);posix_spawn_file_actions_addopen(&f2,0,"/dev/null",O_RDONLY,0);double b=now();if(posix_spawnp(&p,av[i][0],&f2,0,av[i],environ)){perror(av[i][0]);return 1;}close(pp[1]);while(read(pp[0],bf,sizeof bf)>0);waitpid(p,&st,0);close(pp[0]);posix_spawn_file_actions_destroy(&f2);t[i*n+r]=now()-b;}
 for(int i=0;i<k;i++){qsort(t+i*n,n,sizeof(double),cmp);printf("%8.2f med %8.2f p90 %8.2f max  %.90s\n",t[i*n+n/2],t[i*n+n*9/10],t[i*n+n-1],v[i+2]);}}
