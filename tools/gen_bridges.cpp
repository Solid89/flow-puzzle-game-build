// Finds candidate Tiny Railway boards. Usage: gen_bridges size colours bridges seconds seed
// Same method as gen.cpp, without valves. A bridge square is two places in one: a level track that only goes left-right
// and one beneath it that only goes up-down, both to be used. No line crosses itself.
// Starts from a full board and keeps it full while line ends trade squares, steering towards lines that go round each
// other. A valve is then put wherever it rules out another answer, until one answer is left; valves not needed are taken out.
#include <bits/stdc++.h>
using namespace std; typedef vector<int> P; int n,NN; mt19937 R; int Nb[120][4],Nc[120],Cl[120];vector<int> Br;   // Cl: the square a place is on
bool clean(const P&p){static int s[120],t=0;t++;for(int c:p){if(s[Cl[c]]==t)return false;s[Cl[c]]=t;}
 for(size_t i=0;i<p.size();i++){int k=0;int c=Cl[p[i]];if(c>=n)k+=s[c-n]==t;if(c<n*n-n)k+=s[c+n]==t;if(c%n)k+=s[c-1]==t;if(c%n<n-1)k+=s[c+1]==t;if(k>((i==0||i+1==p.size())?1:2))return false;}   // never beside itself
 for(size_t i=2;i+1<p.size();i++){auto D=[&](size_t j){return Cl[p[j]]-Cl[p[j-1]];};bool a=D(i-1)!=D(i),b=D(i)!=D(i+1);if(a&&b)return false;}                    // no staircases
 return true;}
int turns(const P&p){int t=0;for(size_t i=1;i+1<p.size();i++)t+=Cl[p[i]]-Cl[p[i-1]]!=Cl[p[i+1]]-Cl[p[i]];return t;}
int man(const P&p){int a=Cl[p[0]],b=Cl[p.back()];return abs(a/n-b/n)+abs(a%n-b%n);}
bool onb(int c){return Nc[c]==2&&(c>=n*n||count(Br.begin(),Br.end(),c));}
double cost(const P&p){int m=man(p),l=p.size();return 3.*(onb(p[0])+onb(p.back()))+(turns(p)==0?3.:0)+(l==3?1.5:0)+(l>3*n?(l-3*n)*.5:0)-min(3.,(l-1-m)*.5);}
// Counts answers: always extends the line end with the fewest choices, from both dots.
struct Solver{int K,lim;long nodes=0,guess=0,cap;vector<int>g,vd;vector<array<int,2>>h;vector<char>fin;vector<int>sg;vector<P>A,B;vector<vector<P>>sols;int empt;bool over=false;
 bool step(int u,int v,int side,int&s){int d=v-u;for(int c:{u,v})if(vd[c]){int x=vd[c]==d?1:vd[c]==-d?-1:0;if(!x)return false;if(side)x=-x;if(s&&s!=x)return false;s=x;}return true;}
 bool dead(){static int reg[120],st[120];fill(reg,reg+NN,-1);unsigned share=0;for(int i=0;i<K;i++)if(fin[i])share|=1u<<i;else for(int q=0;q<Nc[h[i][0]];q++)if(Nb[h[i][0]][q]==h[i][1])share|=1u<<i;
  for(int c=0;c<NN;c++)if(g[c]<0){int f=0;for(int q=0;q<Nc[c];q++){int x=Nb[c][q];if(g[x]<0||(!fin[g[x]]&&(x==h[g[x]][0]||x==h[g[x]][1])))f++;}if(f<2)return true;}
  for(int c=0;c<NN;c++)if(vd[c]&&g[c]<0)for(int x:{c-vd[c],c+vd[c]})if(g[x]>=0&&(fin[g[x]]||(x!=h[g[x]][0]&&x!=h[g[x]][1])))return true;   // an unused valve needs both its ends open: a player sees that at once
  for(int c=0;c<NN;c++)if(g[c]<0&&reg[c]<0){unsigned a=0,b=0;int top=0;st[top++]=c;reg[c]=c;while(top){int u=st[--top];for(int q=0;q<Nc[u];q++){int x=Nb[u][q];if(g[x]<0){if(reg[x]<0)reg[x]=c,st[top++]=x;}else if(!fin[g[x]]){if(x==h[g[x]][0])a|=1u<<g[x];if(x==h[g[x]][1])b|=1u<<g[x];}}}if(!(a&b))return true;share|=a&b;}
  return share!=(1u<<K)-1;}
 void go(){nodes++;if(nodes>cap){over=true;return;}if((int)sols.size()>=lim)return;
  int bi=-1,bs=0,bn=9,opt[4],bo[4];bool any=false;
  for(int i=0;i<K&&bn>1;i++)if(!fin[i]){any=true;for(int s=0;s<2;s++){int u=h[i][s],m=0;for(int q=0;q<Nc[u];q++){int v=Nb[u][q],t=sg[i];if((g[v]<0||v==h[i][!s])&&step(u,v,s,t))opt[m++]=v;}if(m<bn){bn=m;bi=i;bs=s;copy(opt,opt+m,bo);}if(!m)return;}}
  if(!any){if(!empt){vector<P>r;for(int i=0;i<K;i++){P p=A[i];for(int j=B[i].size()-1;j>=0;j--)p.push_back(B[i][j]);r.push_back(p);}sols.push_back(r);}return;}
  if(bn>1)guess++;int i=bi,s=bs,u=h[i][s],o=sg[i];
  for(int m=0;m<bn;m++){int v=bo[m],t=o;step(u,v,s,t);sg[i]=t;if(v==h[i][!s]){fin[i]=1;if(!dead())go();fin[i]=0;}
   else{g[v]=i;empt--;h[i][s]=v;(s?B:A)[i].push_back(v);if(!dead())go();(s?B:A)[i].pop_back();h[i][s]=u;g[v]=-1;empt++;}sg[i]=o;if(over||(int)sols.size()>=lim)return;}}
 int run(const vector<P>&ps,const map<int,int>&vs,int L,long C){K=ps.size();lim=L;cap=C;g.assign(NN,-1);vd.assign(NN,0);for(auto&v:vs)vd[v.first]=v.second;h.resize(K);fin.assign(K,0);sg.assign(K,0);A.assign(K,{});B.assign(K,{});
  for(int i=0;i<K;i++){int a=ps[i][0],b=ps[i].back();h[i]={a,b};g[a]=g[b]=i;A[i]={a};B[i]={b};}empt=NN-2*K;go();return over?-1:(int)sols.size();}};
void grid(){NN=n*n+Br.size();vector<int>low(n*n,-1);for(size_t i=0;i<Br.size();i++)low[Br[i]]=n*n+i;for(int i=0;i<NN;i++)Nc[i]=0,Cl[i]=i<n*n?i:Br[i-n*n];
 auto join=[&](int a,int b){Nb[a][Nc[a]++]=b;Nb[b][Nc[b]++]=a;};
 for(int c=0;c<n*n;c++){if(c%n<n-1)join(c,c+1);if(c+n<n*n)join(low[c]<0?c:low[c],low[c+n]<0?c+n:low[c+n]);}}
// "gen_bridges rate" reads boards (size colours bridges, dot pairs, bridge squares) and prints answers and guesses for each
int rate(){int K,B;while(cin>>n>>K>>B){vector<P>ps(K,P(2));for(auto&p:ps)cin>>p[0]>>p[1];Br.assign(B,0);for(int&x:Br)cin>>x;grid();Solver s;int k=s.run(ps,{},2,60000000);printf("%d %ld\n",k,s.guess);}return 0;}
int main(int c,char**v){if(c==2)return rate();n=atoi(v[1]);int K=atoi(v[2]),B=atoi(v[3]);double sec=atof(v[4]);R.seed(atoi(v[5]));
 auto t0=chrono::steady_clock::now();auto now=[&]{return chrono::duration<double>(chrono::steady_clock::now()-t0).count();};set<string>seen;long tried=0;
 auto U=[&]{return R()/4294967296.;};
 while(now()<sec){Br.clear();for(int g=0;g<200&&(int)Br.size()<B;g++){int x=1+R()%(n-2),y=1+R()%(n-2);bool ok=true;for(int b:Br)if(abs(b%n-x)+abs(b/n-y)<3||b%n==x||b/n==y)ok=false;if(ok)Br.push_back(y*n+x);}if((int)Br.size()<B)continue;sort(Br.begin(),Br.end());grid();
  vector<P>ps;for(int r=0;r<n;r++){P p;for(int x=0;x<n;x++)p.push_back(r*n+x);ps.push_back(p);}for(int i=n*n;i<NN;i++)ps.push_back({i});
  for(int round=0;round<12&&now()<sec;round++){
   for(int it=0;it<6000;it++){double T=it<2500?1.6:.45;int a=R()%ps.size();if(R()%2)reverse(ps[a].begin(),ps[a].end());int e=ps[a].back(),x=Nb[e][R()%Nc[e]],b=-1;
    for(size_t j=0;j<ps.size();j++)if((int)j!=a&&(ps[j][0]==x||ps[j].back()==x))b=j;if(b<0)continue;if(ps[b].back()!=x)reverse(ps[b].begin(),ps[b].end());
    if((int)ps.size()>K){P q=ps[b];q.insert(q.end(),ps[a].rbegin(),ps[a].rend());if(clean(q)){ps[b]=q;ps.erase(ps.begin()+a);continue;}}
    if(ps[a].size()<=3)continue;P q=ps[b],p=ps[a];q.push_back(e);p.pop_back();if(!clean(q))continue;double d=cost(p)+cost(q)-cost(ps[a])-cost(ps[b]);if(d>0&&U()>exp(-d/T))continue;ps[a]=p;ps[b]=q;}
   if((int)ps.size()!=K)continue;
   int wrap=0,str=0,det=0;for(auto&p:ps){int x=(int)p.size()-1-man(p);wrap+=x>0;det+=x;str+=turns(p)==0;}if(str>1||wrap<3)continue;
   bool eb=false;for(auto&p:ps)eb|=onb(p[0])||onb(p.back());if(eb)continue;
   tried++;Solver s;if(s.run(ps,{},2,60000)!=1)continue;
   string ks;for(auto&p:ps)ks+=to_string(min(p[0],p.back())*100+max(p[0],p.back()))+",";if(!seen.insert(ks).second)continue;
   printf("{\"n\":%d,\"wrap\":%d,\"det\":%d,\"str\":%d,\"guess\":%ld,\"paths\":[",n,wrap,det,str,s.guess);
   for(size_t i=0;i<ps.size();i++){printf("%s[",i?",":"");for(size_t j=0;j<ps[i].size();j++)printf("%s%d",j?",":"",Cl[ps[i][j]]);printf("]");}printf("],\"bridges\":[");for(size_t i=0;i<Br.size();i++)printf("%s%d",i?",":"",Br[i]);printf("]}\n");fflush(stdout);}}
 fprintf(stderr,"%d K%d B%d: %ld boards tried\n",n,K,B,tried);
}
