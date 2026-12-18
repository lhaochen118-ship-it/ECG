// Maximize forecast release value at one remaining acquisition.
// Variables are relative sampling rates. Leaf values use unnormalised Brier units.
#include <algorithm>
#include <vector>
#include <cmath>
#include <numeric>
using namespace std;
struct Edge{double slope,dx;int i;};
struct Leaf{
 double q,a,l,m,prob,peak,best,break0,break1;
 Leaf(double Q,double A,double L,double M,double P):q(Q),a(max(0.,A)),l(L),m(M),prob(P){
   peak=a==0?0:(q>0?min(1.,a/(2*q)):1.);
   double b=l*a;
   best=(a==0?0:(l==0?peak:min(peak,2*a/(2*q+b+hypot(2*q,b)))));
   break0=m-l*peak;break1=m-l*best;
 }
 double val(double x,double lx,double &der,double &step,double &mass)const{
   if(lx<=break0){step=peak;mass=x;der=step*(a-q*step);}
   else if(lx>=break1 || l==0){step=best;mass=exp(min(lx,break1));der=0;}
   else{step=clamp((m-lx)/l,best,peak);mass=x;der=max(0.,step*(a-q*step)-(a-2*q*step)/l);}
   if(!step)mass=0;
   return mass*step*(a-q*step);
 }
};
extern "C" int allocate(int R,int N,int K,int J,const double *p,const double *Q,const double *A,const double *L,const double *M,const double *P,const double *grid,double *ratio,double *out){
 vector<Leaf> leaf; vector<Edge> edges; vector<double> logg(J),sub(N);
 for(int j=0;j<J;j++)logg[j]=log(grid[j]);
 for(int r=0;r<R;r++){
   int base=r*N;
   edges.clear();leaf.clear();
   double fixed=0,best=0,d,s,z;
   for(int i=0;i<N;i++){
     int k=base+i;ratio[k]=grid[0];
     for(int a=k*K;a<(k+1)*K;a++)leaf.emplace_back(Q[k],A[a],L[a],M[a],P[a]);
     double prev=0,prevs=1e100;
     for(int j=0;j<J;j++){
       double now=0;
       for(int y=0;y<K;y++){auto &f=leaf[i*K+y];now+=f.prob*f.val(grid[j],logg[j],d,s,z);}
       if(grid[j]==1.)fixed+=now*p[k];
       if(j){
         double dx=grid[j]-grid[j-1],slope=(now-prev)/dx;
         if(slope>prevs+1e-8)return 1;
         edges.push_back({min(prevs,slope),dx,i});prevs=min(prevs,slope);
       }
       prev=now;
     }
   }
   stable_sort(edges.begin(),edges.end(),[](const Edge& a,const Edge& b){return a.slope>b.slope;});
   double rem=1-grid[0],dual=0;
   for(auto e:edges){
     if(rem<=1e-15)break;
     int k=base+e.i;
     if(e.slope<=1e-15)break;
     double v=min(e.dx,rem/p[k]);rem-=v*p[k];ratio[k]+=v;
   }
   // Tie-break zero marginal value by projecting upwards toward the reference.
   for(double cap:{1.,grid[J-1]}){
     double need=0;
     for(int i=base;i<base+N;i++)need+=p[i]*max(0.,cap-ratio[i]);
     double amount=min(need,max(0.,rem));
     if(need>0)for(int i=base;i<base+N;i++)ratio[i]+=max(0.,cap-ratio[i])*amount/need;
     rem-=amount;
   }
   if(abs(rem)>1e-10)return 2;
   // Refine via pairwise KKT exchanges, preserving the weighted sum.
   auto grad=[&](int i,double u){
     double g=0,lg=log(u),f1,f2,f3;
     for(int y=0;y<K;y++){auto &f=leaf[i*K+y];f.val(u,lg,f1,f2,f3);g+=f.prob*f1;}
     return g;
   };
   const double eps=1e-8;
   vector<double> down(N);
   auto setg=[&](int i){
      sub[i]=grad(i,ratio[base+i]+eps);
      down[i]=grad(i,ratio[base+i]-eps);
   };
   for(int i=0;i<N;i++)setg(i);
   for(int it=0;it<4*N;it++){
     int a=-1,b=-1;
     for(int j=0;j<N;j++){
       double v=ratio[base+j];
       if(v<grid[J-1]-1e-11 && (a<0||sub[j]>sub[a]))a=j;
       if(v>grid[0]+1e-11 && (b<0||down[j]<down[b]))b=j;
     }
     if(a<0||b<0||sub[a]-down[b]<1e-6)break;
     double wa=p[base+a],wb=p[base+b];
     double &ua=ratio[base+a],&ub=ratio[base+b];
     double hi=min((grid[J-1]-ua)*wa,(ub-grid[0])*wb),lo=0;
     auto change=[&](double d){return grad(a,ua+d/wa)-grad(b,ub-d/wb);};
     if(change(hi)>=0)lo=hi;
     else for(int j=0;j<35;j++){double m=(hi+lo)*.5;if(change(m)>=0)lo=m;else hi=m;}
     if(lo==0)break;
     ua+=lo/wa;ub-=lo/wb;setg(a);setg(b);
   }
   edges.clear();
   for(int i=0;i<N;i++){
     int k=base+i;double v=0,g=0,x=ratio[k],lx=log(x);
     for(int y=0;y<K;y++){
       auto &f=leaf[i*K+y];v+=f.prob*f.val(x,lx,d,s,z);g+=f.prob*d;
     }
     best+=v*p[k];// Tangents displaced by eps cover kinks. Total slack <= N_original * eps.
     dual+=down[i]*(grid[0]-x)*p[k]+128*eps*p[k];
     edges.push_back({down[i],max(0.,x-grid[0]),i});
     edges.push_back({sub[i],max(0.,grid[J-1]-x),i});
   }
   sort(edges.begin(),edges.end(),[](const Edge& a,const Edge& b){return a.slope>b.slope;});
   rem=1-grid[0];
   for(auto e:edges){double u=min(rem,e.dx*p[base+e.i]);dual+=u*e.slope;rem-=u;}
   if(best<fixed-1e-8||dual< -1e-8)return 3;
   out[3*r]=fixed;out[3*r+1]=best;out[3*r+2]=max(0.,dual);
 }
 return 0;
}
