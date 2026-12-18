// Conditional pair mass optimization. Flat order: block, i, y, j, z.
#include <algorithm>
#include <vector>
#include <cmath>
using namespace std;
struct Seg{double w,s;int id;};
struct Branch{double floor=0;vector<Seg> seg;};
static bool cmp(const Seg&a,const Seg&b){return a.s>b.s;}
extern "C" int solve(int R,int I,int J,int K,const double*q,const double*prior,const double*second,
 const double*c,double floor_ratio,double cap_ratio,int protect,double*mass){
 vector<Branch> F(I*K);
 vector<double> lo(I),x(I),breaks,slopes;
 vector<Seg> root;
 for(int r=0;r<R;r++){
  root.clear();
  double total=0,base=0;
  for(int i=0;i<I;i++){
   lo[i]=0;
   double hi=0;
   for(int j=0;j<J;j++){hi+=cap_ratio*q[i*J+j];total+=q[i*J+j];}
   for(int y=0;y<K;y++){
    auto &b=F[i*K+y];b.floor=0;b.seg.clear();
    for(int j=0;j<J;j++){
     int a=(i*K+y)*J+j;
     double ref=q[i*J+j],l=floor_ratio*ref,h=cap_ratio*ref;
     if(protect)for(int z=0;z<K;z++)l=max(l,min(ref,c[a*K+z]));
     mass[a]=l;b.floor+=l;
     while(l<h){
      double end=h,s=0;
      for(int z=0;z<K;z++)if(c[a*K+z]>l){end=min(end,c[a*K+z]);s+=second[j*K+z];}
      b.seg.push_back({end-l,s,a});l=end;
     }
    }
    lo[i]=max(lo[i],b.floor);
    stable_sort(b.seg.begin(),b.seg.end(),cmp);
   }
   x[i]=lo[i];base+=x[i];
   // Weighted sum of conditional concave envelopes on a common interval.
   vector<pair<double,double>> events;
   double slope=0;
   for(int y=0;y<K;y++){
    auto &b=F[i*K+y];double t=b.floor,prev=0;
    for(auto a:b.seg){
     double ds=(a.s-prev)*prior[i*K+y];
     if(t<=lo[i])slope+=ds;else if(t<hi)events.emplace_back(t,ds);
     t+=a.w;prev=a.s;
    }
   }
   sort(events.begin(),events.end());
   double t=lo[i];
   for(auto e:events){
    if(e.first>t)root.push_back({e.first-t,slope,i});
    slope+=e.second;t=e.first;
   }
   if(hi>t)root.push_back({hi-t,slope,i});
  }
  double rest=total-base;
  stable_sort(root.begin(),root.end(),cmp);
  for(auto a:root){double u=max(0.,min(rest,a.w));x[a.id]+=u;rest-=u;}
  if(abs(rest)>1e-11)return 1;
  for(int i=0;i<I;i++)for(int y=0;y<K;y++){
   auto& b=F[i*K+y];double left=x[i]-b.floor;
   for(auto a:b.seg){double u=max(0.,min(left,a.w));mass[a.id]+=u;left-=u;}
   if(abs(left)>1e-11)return 2;
  }
  q+=I*J;prior+=I*K;second+=J*K;c+=I*J*K*K;mass+=I*J*K;
 }
 return 0;
}
