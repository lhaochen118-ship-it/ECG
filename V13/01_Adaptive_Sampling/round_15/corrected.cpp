// Multistep trial. Forecasts and offsets are public. The only observation
// inside the policy loop is d[pick] after the exponential race.
#include <algorithm>
#include <cmath>
#include <numeric>
using namespace std;
constexpr int N=128;
extern "C" int audit(int R,int T,const double *x,const double *clock,const double *par,
                     double *out,int *history){
 const double *d=x,*q=x+N,*w=q+N,*u0=w+N,*u1=u0+N,*g1=u1+N,*u2=g1+N,*g2=u2+N,*mu=g2+N;
 double low=par[0],fr=par[1],cut=par[2],mix=par[3],bet=par[4],live=par[5],tilt=0.;
 int start=(int)par[7];
 for(int r=0;r<R;r++){
  double residual[N],A[64],rate[N],u[N];int ids[N];iota(ids,ids+N,0);
  copy(clock+r*N,clock+(r+1)*N,residual);
  double odds=0,lognum=0,avg=0,step=0,coin=0,kl=0,sumD=0,sumQ=0,L=0;
  int t=0;
  while(t<T){
   int n=N-t,pos=-1;
   double M=0,H=0,B=0,Z=0,first=1e300;
   double a=(live<0?1.0:1.0/(1.+exp(-clamp(live*odds,-30.,30.))));
   double f=t>=start?mix:0.,c=t>=start?bet:0.;
   for(int j=0;j<n;j++){
    int i=ids[j];
    u[i]=(1-c)*u0[i]+c*(a*u1[i]+(1-a)*u2[i]);
    M+=mu[i];H+=w[i];B+=u[i];
    rate[i]=w[i]*exp(a*g1[i]+(1-a)*g2[i]+clamp(-tilt*L*(mu[i]+(1-low)*q[i]),-2.,2.));
    Z+=rate[i];
   }
   for(int j=0;j<n;j++){
    int i=ids[j];
    double pi=w[i]/H;
    rate[i]=(1-f)*pi+f*rate[i]/Z;
    kl+=rate[i]*log(rate[i]/pi);
    double a0=residual[i]/rate[i];
    if(a0<first){first=a0;pos=j;}
   }
   if(pos<0)return 1;
   for(int j=0;j<n;j++){
    int i=ids[j];residual[i]=max(0.,residual[i]-first*rate[i]);
   }
   int pick=ids[pos];ids[pos]=ids[n-1];history[r*T+t]=pick;
   double y=d[pick];odds+=mu[N+pick];
   if(!(u[pick]+y>0))return 2;
   lognum+=log((u[pick]+y)/rate[pick]);
   double b=par[6]==1?M/H:0.;avg+=b+(y/w[pick]-b)*(w[pick]/H)/rate[pick];sumD+=y;sumQ+=q[pick];A[t]=B;t++;
   L=0;
   for(int j=0;j<t;j++){A[j]+=y;if(!(A[j]>0))return 3;L+=1./A[j];}
   if(t!=4&&t!=8&&t!=12&&t!=16&&t!=24&&t!=32&&t!=48&&t!=64)continue;
   double log0=lognum,Q=0;
   for(int j=0;j<t;j++)log0-=log(A[j]);
   for(int j=0;j<N-t;j++)Q+=q[ids[j]];
   double h=max(log(100.),-1.-log(.0064*L))+1e-10;
   double m=log0-h+(1-low)*L*Q;
   if(m>=0||t==T){
    coin=exp(min(0.,m));step=Q>0?min(1.,low+max(0.,m)/(L*Q)):1.;break;
   }
   if(t>=fr&&avg/t<=cut)break;
  }
  // Offline scoring only.
  double D=0,Q=0;
  for(int j=0;j<N-t;j++){D+=d[ids[j]];Q+=q[ids[j]];}
  double gain=step*(D+(1-step)*Q)/N;
  double true_log=lognum;
  for(int j=0;j<t;j++){if(!(A[j]+D>0))return 4;true_log-=log(A[j]+D);}
  if(coin>0&&gain<=0&&true_log-log(coin)<log(100.)-1e-8)return 5;
  if(coin>0&&gain<0&&log(-gain*coin)>log(.00005)+true_log+1e-8)return 6;
  double *v=out+r*8;
  v[0]=t;v[1]=coin*gain;v[2]=coin;v[3]=coin*(gain<=1e-12);v[4]=coin*max(0.,-gain);
  v[5]=kl;v[6]=step;v[7]=true_log;
 }
 return 0;
}
