// Finds candidate Potion Works boards. Usage: gen size colours valves seconds seed
#include <bits/stdc++.h>
using namespace std; typedef vector<int> P; int n,K,V; mt19937 R; vector<vector<int>> N;
struct Valve{int c,d;}; // d = step (+1,-1,+n,-n)
bool clean(const P&p){vector<char>s(n*n,0);for(int c:p)s[c]=1;
 for(size_t i=0;i<p.size();i++){int k=0;for(int x:N[p[i]])k+=s[x];if(k>((i==0||i+1==p.size())?1:2))return false;}
 for(size_t i=2;i+1<p.size();i++){bool a=p[i-1]-p[i-2]!=p[i]-p[i-1],b=p[i]-p[i-1]!=p[i+1]-p[i];if(a&&b)return false;} // no one-square jogs at all
 return true;}
int turns(const P&p){int t=0;for(size_t i=1;i+1<p.size();i++)t+=p[i]-p[i-1]!=p[i+1]-p[i];return t;}
int man(const P&p){int a=p[0],b=p.back();return abs(a/n-b/n)+abs(a%n-b%n);}
bool part(vector<P>&ps){vector<char>fr(n*n,1);int left=n*n;ps.clear();
 while(left){ if((int)ps.size()==K)return false; int s=-1;double bs=1e9;for(int c=0;c<n*n;c++)if(fr[c]){int k=0;for(int x:N[c])k+=fr[x];double v=k+(R()%1000)/1000.;if(v<bs)bs=v,s=c;}
  P p{s};size_t L=n-2+R()%(n+6);vector<char>in(n*n,0);in[s]=1;
  while(p.size()<L){int b=-1;double bb=1e9;for(int x:N[p.back()])if(fr[x]&&!in[x]){p.push_back(x);bool ok=clean(p);p.pop_back();if(!ok)continue;int k=0;for(int y:N[x])k+=fr[y]&&!in[y];double v=k+(R()%1300)/1000.;if(v<bb)bb=v,b=x;}if(b<0)break;p.push_back(b);in[b]=1;}
  if(p.size()<3)return false;for(int c:p)fr[c]=0;left-=p.size();ps.push_back(p);}
 return (int)ps.size()==K;}
struct Solver{vector<int>g,vd,sg;vector<int>a,b;int sols=0,lim=60;long nodes=0,cap=400000;int empt;vector<vector<P>>all;vector<P>cur;
 bool dead(int i,int h){ // every empty cell needs two ways in and out
  for(int c=0;c<n*n;c++)if(g[c]<0){int f=0;for(int x:N[c]){if(g[x]<0||x==h)f++;else for(size_t j=i;j<a.size();j++)if(x==b[j]||(j>(size_t)i&&x==a[j])){f++;break;}}if(f<2)return true;}return false;}
 bool step(int i,int u,int v,int&s){int d=v-u;for(int c:{u,v})if(vd[c]){if(vd[c]==d){if(s<0)return false;s=1;}else if(vd[c]==-d){if(s>0)return false;s=-1;}else return false;}return true;}
 void go(int i,int h,int s){nodes++;if(sols>=lim||nodes>cap)return;
  for(int v:N[h]){int t=s;if(v==b[i]){if(!step(i,h,v,t))continue;cur[i].push_back(v);if(i+1==(int)a.size()){if(!empt){sols++;all.push_back(cur);}}else if(!dead(i+1,a[i+1])){cur[i+1]={a[i+1]};go(i+1,a[i+1],0);}cur[i].pop_back();}
   else if(g[v]<0){if(!step(i,h,v,t))continue;g[v]=i;empt--;cur[i].push_back(v);if(!dead(i,v))go(i,v,t);cur[i].pop_back();g[v]=-1;empt++;}}}
 int run(const vector<P>&ps,const vector<Valve>&vs){g.assign(n*n,-1);vd.assign(n*n,0);for(auto&v:vs)vd[v.c]=v.d;a.clear();b.clear();for(size_t i=0;i<ps.size();i++){a.push_back(ps[i][0]);b.push_back(ps[i].back());g[a[i]]=g[b[i]]=i;}empt=n*n-2*ps.size();cur.assign(ps.size(),{});cur[0]={a[0]};go(0,a[0],0);return nodes>cap?999:sols;}};
int main(int c,char**v){n=atoi(v[1]);K=atoi(v[2]);V=atoi(v[3]);double sec=atof(v[4]);R.seed(atoi(v[5]));N.resize(n*n);for(int i=0;i<n*n;i++){if(i>=n)N[i].push_back(i-n);if(i<n*n-n)N[i].push_back(i+n);if(i%n)N[i].push_back(i-1);if(i%n<n-1)N[i].push_back(i+1);}
 auto t=chrono::steady_clock::now();set<string>seen;vector<P>ps;
 while(chrono::duration<double>(chrono::steady_clock::now()-t).count()<sec){if(!part(ps))continue;
  int wrap=0,str=0,det=0;for(auto&p:ps){int m=man(p);wrap+=(int)p.size()-1>m;det+=p.size()-1-m;str+=turns(p)==0;}if(str>1)continue;
  vector<int>key;for(auto&p:ps){key.push_back(min(p[0],p.back())*100+max(p[0],p.back()));}sort(key.begin(),key.end());string ks;for(int x:key)ks+=to_string(x)+",";if(!seen.insert(ks).second)continue;
  Solver s;int cnt=s.run(ps,{});vector<Valve>vs;int cntV=cnt;long nodes=s.nodes;
  if(V==0){if(cnt!=1)continue;}
  else{ if(cnt<2||cnt>=60)continue; // the valve has to decide the answer
   bool ok=false;for(int tr=0;tr<12&&!ok;tr++){vs.clear();vector<int>o(ps.size());iota(o.begin(),o.end(),0);shuffle(o.begin(),o.end(),R);
    for(int i:o){if((int)vs.size()==V)break;if(R()%2)reverse(ps[i].begin(),ps[i].end());vector<int>q;for(size_t j=1;j+1<ps[i].size();j++)if(ps[i][j]-ps[i][j-1]==ps[i][j+1]-ps[i][j])q.push_back(j);if(q.empty())continue;int j=q[R()%q.size()];vs.push_back({ps[i][j],ps[i][j]-ps[i][j-1]});}
    if((int)vs.size()<V)continue;Solver z;cntV=z.run(ps,vs);if(cntV!=1)continue;
    ok=true;for(size_t d=0;d<vs.size()&&ok;d++){auto w=vs;w.erase(w.begin()+d);Solver y;if(y.run(ps,w)<2)ok=false;} // every valve is needed
    nodes=z.nodes;}
   if(!ok)continue;}
  printf("{\"wrap\":%d,\"det\":%d,\"str\":%d,\"nodes\":%ld,\"plain\":%d,\"paths\":[",wrap,det,str,nodes,cnt);
  for(size_t i=0;i<ps.size();i++){printf("%s[",i?",":"");for(size_t j=0;j<ps[i].size();j++)printf("%s%d",j?",":"",ps[i][j]);printf("]");}printf("],\"valves\":[");for(size_t i=0;i<vs.size();i++)printf("%s[%d,%d]",i?",":"",vs[i].c,vs[i].d);printf("]}\n");}
}
