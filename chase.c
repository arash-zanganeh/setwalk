/* Optional dependent-load timing probe. C11, POSIX clock. No PMU counters. */
#define _POSIX_C_SOURCE 200809L
#include <time.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

typedef struct node { struct node *next; } node;
static node *volatile sink;

static double stamp(void) {
    struct timespec t;
    if (clock_gettime(CLOCK_MONOTONIC, &t) != 0) exit(3);
    return 1e9*(double)t.tv_sec+(double)t.tv_nsec;
}
static void run(unsigned char *base, unsigned n, unsigned stride, int trial, int order) {
    unsigned reads = 120000u * n;
    /* Same allocation, same base, same order of rows, restart and warm every trial. */
    for (unsigned i=0; i<n; ++i) {
        node *here = (node *)(base+i*stride);
        here->next = (node *)(base+((i+1)%n)*stride);
    }
    node *p=(node *)base;
    for (unsigned i=0;i<1000u*n;++i) p=p->next;
    sink=p;
    double start=stamp();
    for (unsigned i=0;i<reads;++i) p=p->next;
    double elapsed=stamp()-start;
    sink=p;
    if ((unsigned char *)p != base) exit(4);
    printf("%d,%d,%u,%u,%u,%.6f\n",trial,order,n,stride,reads,elapsed/reads);
}
int main(void) {
    unsigned char *buf=0;
    const unsigned size=17*4160+4096, nrows[]={8,9,12,13,16,17};
    const int stride[]={4032,4096,4160};
    const int perm[6][3]={{0,1,2},{1,2,0},{2,0,1},{0,2,1},{2,1,0},{1,0,2}};
    if(posix_memalign((void **)&buf,4096,size)) return 2;
    memset(buf,0,size);
    puts("trial,order,rows,stride_B,reads,ns_per_load");
    for(int t=0;t<24;t++) for(int j=0;j<6;j++) for(int k=0;k<3;k++) {
        unsigned n=nrows[(t+j)%6];
        run(buf,n,stride[perm[(t+n)%6][k]],t+1,k+1);
    }
    free(buf);
    return 0;
}
