// Finds candidate boards for worlds 4 to 10. Usage: gen_worlds world size colours seconds seed
// 1. Lay clean lines over the whole board (as in gen.cpp). 2. If the dots alone already have one answer, drop it: the world's own
// rule would not matter. 3. Otherwise look at a wrong answer and add a feature that the right one obeys and the wrong one does
// not, until only the right one is left. 4. Take away every feature that is not needed.
//   4 ice: a line goes straight over it.      5 portals: two squares that lead to each other.   6 lantern and gate: one line passes both.
//   7 stars: every line passes exactly one.   8 boulder: its square is entered from behind it.  9 current: two squares and the way out, in a row.
//  10 gears: a line bends on a curved one and goes straight on a straight one.
// Answers are counted without looking at the direction of travel, which can only count too many, never too few.
#include <bits/stdc++.h>
using namespace std; typedef vector<int> P; int w,n,N2; mt19937 R; int Nb[100][5],Nc[100]; int mate[100];   // mate: the other end of a portal
bool nextdoor(int a,int b){return abs(a-b)==n||(abs(a-b)==1&&a/n==b/n);}
bool clean(const P&p){static int s[100],t=0;t++;for(int c:p){if(s[c]==t)return false;s[c]=t;}
 for(size_t i=0;i<p.size();i++){int k=0,c=p[i];if(c>=n)k+=s[c-n]==t;if(c<N2-n)k+=s[c+n]==t;if(c%n)k+=s[c-1]==t;if(c%n<n-1)k+=s[c+1]==t;int ok=0;if(i)ok+=nextdoor(p[i-1],c);if(i+1<p.size())ok+=nextdoor(p[i+1],c);if(k>ok)return false;}
 for(size_t i=2;i+1<p.size();i++){if(!nextdoor(p[i-2],p[i-1])||!nextdoor(p[i-1],p[i])||!nextdoor(p[i],p[i+1]))continue;auto D=[&](size_t j){return p[j]-p[j-1];};if(D(i-1)!=D(i)&&D(i)!=D(i+1))return false;}
 return true;}
bool bends(int a,int c,int b){return a-c!=c-b;}
int turns(const P&p){int t=0;for(size_t i=1;i+1<p.size();i++)t+=nextdoor(p[i-1],p[i])&&nextdoor(p[i],p[i+1])&&bends(p[i-1],p[i],p[i+1]);return t;}
int dist(int a,int b){return abs(a/n-b/n)+abs(a%n-b%n);}
int man(const P&p){int a=p[0],b=p.back(),m=dist(a,b);for(int c:p)if(mate[c]>=0)m=min(m,dist(a,c)+1+dist(mate[c],b));return m;}
double cost(const P&p){int m=man(p),l=p.size();return (turns(p)==0?3.:0)+(l==3?1.5:0)+(l>3*n?(l-3*n)*.5:0)-min(3.,(l-1-m)*.5);}
struct Rules{                       // what the features ask of each square
 int kind[100],must[100],pair[100];bool star[100],anystar;   // kind 1 straight, 2 bend; must: a neighbour the line has to use; pair: a square on the same line
 Rules(){fill(kind,kind+100,0);fill(must,must+100,-1);fill(pair,pair+100,-1);fill(star,star+100,false);anystar=false;}
 bool ok(int a,int c,int b)const{   // may a line run a-c-b?
  if(mate[c]>=0)return a==mate[c]||b==mate[c];
  if(kind[c]&&bends(a,c,b)!=(kind[c]==2))return false;
  return must[c]<0||a==must[c]||b==must[c];}};
struct Solver{const Rules&r;int K,lim;long nodes=0,guess=0,cap;vector<int>g,st;vector<array<int,2>>h,pr;vector<char>fin;vector<P>A,B;vector<vector<P>>sols;int empt;bool over=false;
 Solver(const Rules&q):r(q){}
 bool head(int x){int i=g[x];return i>=0&&!fin[i]&&(x==h[i][0]||x==h[i][1]);}
 bool dead(){static int reg[100],st[100];fill(reg,reg+N2,-1);unsigned share=0;for(int i=0;i<K;i++)if(fin[i])share|=1u<<i;else for(int q=0;q<Nc[h[i][0]];q++)if(Nb[h[i][0]][q]==h[i][1])share|=1u<<i;
  for(int c=0;c<N2;c++)if(g[c]<0){bool o[5];int f=0;for(int q=0;q<Nc[c];q++){int x=Nb[c][q];o[q]=g[x]<0||head(x);}
    for(int q=0;q<Nc[c]&&!f;q++)if(o[q])for(int z=q+1;z<Nc[c];z++)if(o[z]&&r.ok(Nb[c][q],c,Nb[c][z])){f=1;break;}if(!f)return true;}
  for(int c=0;c<N2;c++)if(g[c]<0&&reg[c]<0){unsigned a=0,b=0;int top=0;st[top++]=c;reg[c]=c;while(top){int u=st[--top];for(int q=0;q<Nc[u];q++){int x=Nb[u][q];if(g[x]<0){if(reg[x]<0)reg[x]=c,st[top++]=x;}else if(!fin[g[x]]){if(x==h[g[x]][0])a|=1u<<g[x];if(x==h[g[x]][1])b|=1u<<g[x];}}}if(!(a&b))return true;share|=a&b;}
  return share!=(1u<<K)-1;}
 bool may(int i,int s,int v){int u=h[i][s],p=pr[i][s];if(p>=0&&!r.ok(p,u,v))return false;
  if(v==h[i][!s]){int q=pr[i][!s];if(q>=0&&!r.ok(q,v,u))return false;return !r.anystar||st[i]==1;}
  if(g[v]>=0)return false;if(r.star[v]&&st[i])return false;int m=r.pair[v];return m<0||g[m]<0||g[m]==i;}
 void go(){nodes++;if(nodes>cap){over=true;return;}if((int)sols.size()>=lim)return;
  int bi=-1,bs=0,bn=9,opt[5],bo[5];bool any=false;
  for(int i=0;i<K&&bn>1;i++)if(!fin[i]){any=true;for(int s=0;s<2;s++){int m=0,u=h[i][s];for(int q=0;q<Nc[u];q++)if(may(i,s,Nb[u][q]))opt[m++]=Nb[u][q];if(m<bn){bn=m;bi=i;bs=s;copy(opt,opt+m,bo);}if(!m)return;}}
  if(!any){if(!empt){vector<P>o;for(int i=0;i<K;i++){P p=A[i];for(int j=B[i].size()-1;j>=0;j--)p.push_back(B[i][j]);o.push_back(p);}sols.push_back(o);}return;}
  if(bn>1)guess++;int i=bi,s=bs,u=h[i][s],op=pr[i][s];
  for(int m=0;m<bn;m++){int v=bo[m];if(v==h[i][!s]){fin[i]=1;bool bad=false;for(int c=0;c<N2&&!bad;c++)if(r.pair[c]>=0&&g[c]==i&&g[r.pair[c]]!=i)bad=true;if(!bad&&!dead())go();fin[i]=0;}
   else{g[v]=i;st[i]+=r.star[v];empt--;h[i][s]=v;pr[i][s]=u;(s?B:A)[i].push_back(v);if(!dead())go();(s?B:A)[i].pop_back();h[i][s]=u;pr[i][s]=op;g[v]=-1;st[i]-=r.star[v];empt++;}if(over||(int)sols.size()>=lim)return;}}
 int run(const vector<P>&ps,int L,long C){K=ps.size();lim=L;cap=C;g.assign(N2,-1);h.resize(K);pr.assign(K,{-1,-1});fin.assign(K,0);st.assign(K,0);A.assign(K,{});B.assign(K,{});
  for(int i=0;i<K;i++){int a=ps[i][0],b=ps[i].back();h[i]={a,b};g[a]=g[b]=i;A[i]={a};B[i]={b};}empt=N2-2*K;go();return over?-1:(int)sols.size();}};
typedef array<int,4> F;             // one feature: its squares (what they mean depends on the world)
struct Sol{int id[100],a[100],b[100];Sol(const vector<P>&s){for(size_t i=0;i<s.size();i++)for(size_t j=0;j<s[i].size();j++){int c=s[i][j];id[c]=i;a[c]=j?s[i][j-1]:-1;b[c]=j+1<s[i].size()?s[i][j+1]:-1;}}bool in(int c)const{return a[c]>=0&&b[c]>=0;}bool joined(int c,int d)const{return a[c]==d||b[c]==d;}};
bool obeys(const Sol&s,const F&f){
 if(w==4||w==10)return bends(s.a[f[0]],f[0],s.b[f[0]])==(f[1]==2);
 if(w==6)return s.id[f[0]]==s.id[f[1]];
 if(w==8)return s.joined(f[1],f[0]);
 return s.joined(f[0],f[1])&&s.joined(f[1],f[2]);}
Rules rules(const vector<F>&fs){Rules r;for(auto&f:fs){if(w==4||w==10)r.kind[f[0]]=f[1];if(w==6)r.pair[f[0]]=f[1],r.pair[f[1]]=f[0];if(w==8)r.must[f[1]]=f[0];if(w==9)r.must[f[0]]=f[1],r.must[f[1]]=f[2];}return r;}
void cells(const F&f,vector<int>&o){if(w==4||w==10)o={f[0]};if(w==6)o={f[0],f[1]};if(w==8)o={f[1],f[2]};if(w==9)o={f[0],f[1]};}
vector<P> ps;
// Can every line still be drawn in one stroke, in some order? dir: which way each line runs (0 any).
bool drawable(const vector<F>&fs,const Sol&s){int K=ps.size();vector<int>dir(K,0);vector<int>pos(N2);for(auto&p:ps)for(size_t j=0;j<p.size();j++)pos[p[j]]=j;
 auto set=[&](int i,int d){if(dir[i]&&dir[i]!=d)return false;dir[i]=d;return true;};vector<pair<int,int>>before;
 for(auto&f:fs){if(w==6&&!set(s.id[f[0]],pos[f[0]]<pos[f[1]]?1:-1))return false;
  if(w==9&&!set(s.id[f[0]],pos[f[0]]<pos[f[1]]?1:-1))return false;
  if(w==8){int i=s.id[f[1]],j=s.id[f[2]];if(!set(i,pos[f[0]]<pos[f[1]]?1:-1))return false;if(i==j){if((pos[f[2]]-pos[f[1]])*dir[i]<0)return false;}else before.push_back({i,j});}}
 vector<int>left(K,0);for(int k=0;k<K;k++)for(int i=0;i<K;i++)if(!left[i]){bool ok=true;for(auto&e:before)if(e.second==i&&!left[e.first])ok=false;if(ok)left[i]=1;}
 return count(left.begin(),left.end(),0)==0;}
bool fits(const vector<F>&fs,const F&f,const Sol&s){vector<int>a,b;cells(f,a);for(auto&g:fs){cells(g,b);for(int x:a)for(int y:b)if(x==y)return false;
   if(w==6&&s.id[f[0]]==s.id[g[0]])return false;if((w==8||w==9)){for(int x:a)for(int y:b)if(dist(x,y)<2)return false;}}
 if(w==8)for(auto&g:fs)if(f[0]==g[1]||f[0]==g[2]||g[0]==f[1]||g[0]==f[2])return false;
 auto t=fs;t.push_back(f);return drawable(t,s);}
int main(int c,char**v){w=atoi(v[1]);n=atoi(v[2]);N2=n*n;int K=atoi(v[3]);double sec=atof(v[4]);R.seed(atoi(v[5])*100+w);
 auto t0=chrono::steady_clock::now();auto now=[&]{return chrono::duration<double>(chrono::steady_clock::now()-t0).count();};long tried=0,made=0;auto U=[&]{return R()/4294967296.;};
 int most=w==4?(n<8?5:8):w==6?2:w==8?(n<7?2:4):w==9?(n<7?2:4):w==10?(n<8?5:8):0;const long CAP=60000;
 while(now()<sec){fill(mate,mate+100,-1);for(int i=0;i<N2;i++){Nc[i]=0;if(i>=n)Nb[i][Nc[i]++]=i-n;if(i<N2-n)Nb[i][Nc[i]++]=i+n;if(i%n)Nb[i][Nc[i]++]=i-1;if(i%n<n-1)Nb[i][Nc[i]++]=i+1;}
  ps.clear();vector<P>por;
  if(w==5){int B=n<7?1:1+R()%(n<9?2:3);P all;for(int g=0;g<400&&(int)por.size()<B;g++){int a=R()%N2,b=R()%N2;if(dist(a,b)<max(3,n/2))continue;bool ok=true;for(int x:all)if(dist(x,a)<2||dist(x,b)<2)ok=false;if(!ok)continue;all.push_back(a);all.push_back(b);por.push_back({a,b});mate[a]=b;mate[b]=a;Nb[a][Nc[a]++]=b;Nb[b][Nc[b]++]=a;}if((int)por.size()<B)continue;ps=por;}
  for(int r=0;r<n;r++){P p;for(int x=0;x<=n;x++){if(x==n||mate[r*n+x]>=0){if(p.size())ps.push_back(p);p.clear();}else p.push_back(r*n+x);}}
  for(int round=0;round<12&&now()<sec;round++){
   for(int it=0;it<6000;it++){double T=it<2500?1.6:.45;int a=R()%ps.size();if(R()%2)reverse(ps[a].begin(),ps[a].end());int e=ps[a].back(),q=R()%Nc[e],x=Nb[e][q],b=-1;if(x==mate[e])continue;
    for(size_t j=0;j<ps.size();j++)if((int)j!=a&&(ps[j][0]==x||ps[j].back()==x))b=j;if(b<0)continue;if(ps[b].back()!=x)reverse(ps[b].begin(),ps[b].end());
    if((int)ps.size()>K){P q=ps[b];q.insert(q.end(),ps[a].rbegin(),ps[a].rend());if(clean(q)){ps[b]=q;ps.erase(ps.begin()+a);continue;}}
    if(ps[a].size()<=3||mate[e]>=0||mate[ps[a][ps[a].size()-2]]>=0)continue;P q2=ps[b],p=ps[a];q2.push_back(e);p.pop_back();if(!clean(q2))continue;double d=cost(p)+cost(q2)-cost(ps[a])-cost(ps[b]);if(d>0&&U()>exp(-d/T))continue;ps[a]=p;ps[b]=q2;}
   if((int)ps.size()!=K)continue;int wrap=0,str=0,det=0;bool bad=false;for(auto&p:ps){int x=(int)p.size()-1-man(p);wrap+=x>0;det+=x;str+=turns(p)==0;bad|=p.size()<3||mate[p[0]]>=0||mate[p.back()]>=0;}if(str>1||wrap<3||bad)continue;
   tried++;vector<F>fs;vector<int>stars;long guess=0;Sol me(ps);Rules none;
   auto look=[&](const Rules&r,vector<Sol>*wrong){Solver s(r);int k=s.run(ps,2,CAP);guess=s.guess;if(wrong&&k!=1)for(auto&o:s.sols){Sol t(o);bool same=true;for(int c=0;c<N2;c++)same&=t.id[c]==me.id[c]&&(t.a[c]==me.a[c]?t.b[c]==me.b[c]:t.a[c]==me.b[c]&&t.b[c]==me.a[c]);if(!same)wrong->push_back(t);}return k;};
   if(w==5){if(look(none,0)!=1)continue;}
   else if(w==7){vector<Sol>bad;if(look(none,&bad)==1||bad.empty())continue;bool good=false;
    for(int t=0;t<14&&!good;t++){bool hit=false;for(int u=0;u<300&&!hit;u++){stars.clear();for(auto&p:ps)stars.push_back(p[1+R()%(p.size()-2)]);hit=true;for(auto&s:bad){vector<int>z(K,0);for(int c:stars)z[s.id[c]]++;if(*max_element(z.begin(),z.end())<2){hit=false;break;}}}
     if(!hit)break;Rules r;r.anystar=true;for(int c:stars)r.star[c]=true;size_t was=bad.size();int k=look(r,&bad);if(k==1)good=true;else if(bad.size()==was)break;}
    if(!good)continue;}
   else{vector<Sol>bad;int k=look(none,&bad);if(k==1)continue;
    vector<F>all;for(size_t i=0;i<ps.size();i++){P&p=ps[i];int L=p.size();
      if(w==4||w==10)for(int j=1;j+1<L;j++){int z=bends(p[j-1],p[j],p[j+1])?2:1;if(w==10||z==1)all.push_back({p[j],z,0,0});}
      if(w==6)for(int j=1;j+1<L;j++)for(int q=1;q+1<L;q++)if(abs(j-q)>1&&dist(p[j],p[q])>1)all.push_back({p[j],p[q],0,0});
      for(int z:{1,-1})for(int j=1;j+1<L;j++){int a=p[j-z],b=p[j],h=b+(b-a);if(h<0||h>=N2||!nextdoor(b,h))continue;
       if(w==8){if(me.in(h)&&h!=a)all.push_back({a,b,h,0});}
       if(w==9&&me.in(a)&&p[j+z]==h)all.push_back({a,b,h,0});}}
    bool good=false;for(int t=0;t<40&&!bad.empty();t++){Sol&s=bad.back();vector<F>can;for(auto&f:all)if(!obeys(s,f)&&fits(fs,f,me))can.push_back(f);if(can.empty()||(int)fs.size()>=most)break;
      if(w==10){vector<F>b2;for(auto&f:can)if(f[1]==2)b2.push_back(f);if(b2.size()&&R()%3)can=b2;}
      fs.push_back(can[R()%can.size()]);size_t was=bad.size();k=look(rules(fs),&bad);if(k==1){good=true;break;}if(bad.size()==was)break;}
    if(!good)continue;
    for(int i=fs.size()-1;i>=0;i--){auto t=fs;t.erase(t.begin()+i);if(look(rules(t),0)==1)fs=t;}if(look(rules(fs),0)!=1||fs.empty())continue;}
   made++;printf("{\"n\":%d,\"wrap\":%d,\"det\":%d,\"str\":%d,\"guess\":%ld,\"paths\":[",n,wrap,det,str,guess);
   for(size_t i=0;i<ps.size();i++){printf("%s[",i?",":"");for(size_t j=0;j<ps[i].size();j++)printf("%s%d",j?",":"",ps[i][j]);printf("]");}printf("],\"f\":[");
   if(w==5)for(auto&p:por)fs.push_back({p[0],p[1],0,0});if(w==7)for(int c:stars)fs.push_back({c,0,0,0});
   for(size_t i=0;i<fs.size();i++)printf("%s[%d,%d,%d]",i?",":"",fs[i][0],fs[i][1],fs[i][2]);printf("]}\n");fflush(stdout);}}
 fprintf(stderr,"w%d %d K%d: %ld tried %ld made\n",w,n,K,tried,made);
}
