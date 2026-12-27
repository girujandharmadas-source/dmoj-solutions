/*
 * Problem: CCC '15 S2 - Jerseys
 * Problem Code: ccc15s2
 * DMOJ URL: https://dmoj.ca/problem/ccc15s2
 * Language: C++
 */

#include <iostream>
#include <string>
int j,a,n,k;
int main(){auto&i=std::cin;char c;i>>j>>a;std::string v(j,0);for(char&x:v)i>>x;while(a--)i>>c>>n,n>0&n<=j&&v[--n]<=c?v[n]=99,k++:0;std::cout<<k<<'\n';}
