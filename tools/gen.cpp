// Finds candidate Potion Works boards. Usage: gen size colours minvalves maxvalves seconds seed
// Starts from a full board and keeps it full while line ends trade squares, steering towards lines that go round each
// other. A valve is then put wherever it rules out another answer, until one answer is left; valves not needed are taken out.
#include <bits/stdc++.h>
using namespace std; typedef vector<int> P; int n,NN; mt19937 R; int Nb[100][4],Nc[100];
bool clean(const P&p){static int s[100],t=0;t++;for(int c:p)s[c]=t;
 for(size_t i=0;i<p.size();i++){int k=0;for(int q=0;q<Nc[p[i]];q++)k+=s[Nb[p[i]][q]]==t;if(k>((i==0||i+1==p.size())?1:2))return false;}   // never beside itself
 for(size_t i=2;i+1<p.size();i++){bool a=p[i-1]-p[i-2]!=p[i]-p[i-1],b=p[i]-p[i-1]!=p[i+1]-p[i];if(a&&b)return false;}                    // no staircases
 return true;}
int turns(const P&p){int t=0;for(size_t i=1;i+1<p.size();i++)t+=p[i]-p[i-1]!=p[i+1]-p[i];return t;}
int man(const P&p){int a=p[0],b=p.back();return abs(a/n-b/n)+abs(a%n-b%n);}
double cost(const P&p){int m=man(p),l=p.size();return (turns(p)==0?3.:0)+(l==3?1.5:0)+(l>3*n?(l-3*n)*.5:0)-min(3.,(l-1-m)*.5);}
// Counts answers: always extends the line end with the fewest choices, from both dots.
struct Solver{int K,lim;long nodes=0,guess=0,cap;vector<int>g,vd;vector<array<int,2>>h;vector<char>fin;vector<int>sg;vector<P>A,B;vector<vector<P>>sols;int empt;bool over=false;
 bool step(int u,int v,int side,int&s){int d=v-u;for(int c:{u,v})if(vd[c]){int x=vd[c]==d?1:vd[c]==-d?-1:0;if(!x)return false;if(side)x=-x;if(s&&s!=x)return false;s=x;}return true;}
 bool dead(){static int reg[100],st[100];fill(reg,reg+NN,-1);unsigned share=0;for(int i=0;i<K;i++)if(fin[i])share|=1u<<i;else for(int q=0;q<Nc[h[i][0]];q++)if(Nb[h[i][0]][q]==h[i][1])share|=1u<<i;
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
void grid(){NN=n*n;for(int i=0;i<NN;i++){int&k=Nc[i];k=0;if(i>=n)Nb[i][k++]=i-n;if(i<NN-n)Nb[i][k++]=i+n;if(i%n)Nb[i][k++]=i-1;if(i%n<n-1)Nb[i][k++]=i+1;}}
// "gen rate" reads boards from stdin (size colours valves, dot pairs, then valve square and step) and prints how many guesses each needs
int rate(){int K,V;while(cin>>n>>K>>V){grid();vector<P>ps(K,P(2));for(auto&p:ps)cin>>p[0]>>p[1];map<int,int>vs;for(int i=0;i<V;i++){int a,b;cin>>a>>b;vs[a]=b;}Solver s;int k=s.run(ps,vs,2,20000000);printf("%d %ld\n",k,s.guess);}return 0;}
int main(int c,char**v){if(c==2)return rate();n=atoi(v[1]);int K=atoi(v[2]),Vn=atoi(v[3]),Vx=atoi(v[4]);double sec=atof(v[5]);R.seed(atoi(v[6]));
 grid();
 auto t0=chrono::steady_clock::now();auto now=[&]{return chrono::duration<double>(chrono::steady_clock::now()-t0).count();};set<string>seen;long tried=0;
 auto U=[&]{return R()/4294967296.;};
 while(now()<sec){vector<P>ps;for(int r=0;r<n;r++){P p;for(int x=0;x<n;x++)p.push_back(r*n+x);ps.push_back(p);}
  if(R()%2)for(auto&p:ps)for(int&x:p)x=(x%n)*n+x/n;
  for(int round=0;round<40&&now()<sec;round++){
   for(int it=0;it<6000;it++){double T=it<2500?1.6:.45;int a=R()%ps.size();if(R()%2)reverse(ps[a].begin(),ps[a].end());int e=ps[a].back(),x=Nb[e][R()%Nc[e]],b=-1;
    for(size_t j=0;j<ps.size();j++)if((int)j!=a&&(ps[j][0]==x||ps[j].back()==x))b=j;if(b<0)continue;if(ps[b].back()!=x)reverse(ps[b].begin(),ps[b].end());
    if((int)ps.size()>K){P q=ps[b];q.insert(q.end(),ps[a].rbegin(),ps[a].rend());if(clean(q)){ps[b]=q;ps.erase(ps.begin()+a);continue;}}
    if(ps[a].size()<=3)continue;P q=ps[b],p=ps[a];q.push_back(e);p.pop_back();if(!clean(q))continue;double d=cost(p)+cost(q)-cost(ps[a])-cost(ps[b]);if(d>0&&U()>exp(-d/T))continue;ps[a]=p;ps[b]=q;}
   if((int)ps.size()!=K)continue;
   int wrap=0,str=0,det=0;for(auto&p:ps){int x=(int)p.size()-1-man(p);wrap+=x>0;det+=x;str+=turns(p)==0;}if(str>1||wrap<3)continue;
   tried++;map<int,int>vs;Solver s;bool ok=false;auto same=[&](const vector<P>&z){for(size_t i=0;i<ps.size();i++)if(z[i]!=ps[i])return false;return true;};
   for(;;){Solver z;int k=z.run(ps,vs,2,40000);if(k<1)break;if(k==1){ok=true;s=z;break;}if((int)vs.size()==Vx)break;
    auto&alt=same(z.sols[0])?z.sols[1]:z.sols[0];vector<int>ax(NN,0);for(auto&p:alt)for(size_t j=1;j+1<p.size();j++)if(p[j]-p[j-1]==p[j+1]-p[j])ax[p[j]]=abs(p[j]-p[j-1]);
    vector<pair<int,int>>q;for(auto&p:ps)for(size_t j=1;j+1<p.size();j++){int d=p[j]-p[j-1];if(d==p[j+1]-p[j]&&ax[p[j]]!=abs(d)&&!vs.count(p[j]))q.push_back({p[j],d});}
    if(q.empty())break;vs.insert(q[R()%q.size()]);}
   if(!ok)continue;for(auto w=vs;auto&x:w){auto y=vs;y.erase(x.first);Solver z;if(z.run(ps,y,2,40000)==1){vs=y;s=z;}}
   if((int)vs.size()<Vn)continue;
   string ks;for(auto&p:ps)ks+=to_string(min(p[0],p.back())*100+max(p[0],p.back()))+",";if(!seen.insert(ks).second)continue;
   printf("{\"n\":%d,\"wrap\":%d,\"det\":%d,\"str\":%d,\"guess\":%ld,\"nodes\":%ld,\"paths\":[",n,wrap,det,str,s.guess,s.nodes);
   for(size_t i=0;i<ps.size();i++){printf("%s[",i?",":"");for(size_t j=0;j<ps[i].size();j++)printf("%s%d",j?",":"",ps[i][j]);printf("]");}printf("],\"valves\":[");int f=0;for(auto&x:vs)printf("%s[%d,%d]",f++?",":"",x.first,x.second);printf("]}\n");fflush(stdout);}}
 fprintf(stderr,"%d K%d: %ld boards tried\n",n,K,tried);
}
