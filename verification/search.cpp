// C++20, CaDiCaL 2.1.3. Usage: search m n colors shiftX shiftY conflictLimit [pal|inv]
// Orbit restriction is optional. A failed restricted search proves no global bound.
#include "cadical.hpp"
#include <algorithm>
#include <array>
#include <cstdlib>
#include <iostream>
#include <map>
#include <string>
#include <vector>
using namespace std;
int main(int argc, char** argv) {
    if(argc!=7 && argc!=8) return 2;
    string mode=argc==8?argv[7]:"full";
    bool palette=mode=="pal", inversion=mode=="inv";
    if(!palette && !inversion && mode!="full") return 2;
    int m=atoi(argv[1]),n=atoi(argv[2]),k=atoi(argv[3]),a=atoi(argv[4]),b=atoi(argv[5]),budget=atoi(argv[6]);
    if(m<3||n<3||m>51||n>51||k<1||k>60||a<0||b<0||a>=m||b>=n||budget<=0) return 2;
    if(inversion && (a||b)) return 2;
    int N=m*n;
    auto id=[&](int i,int j){return ((i+m)%m)*n+(j+n)%n;};
    auto shift=[&](int x){return id(x/n+a,x%n+b);};
    vector<int> rep(N,-1);
    for(int x=0;x<N;x++) if(rep[x]<0){
        int y=x; do {rep[y]=x; y=shift(y);}while(y!=x);
    }
    CaDiCaL::Solver sat;
    sat.set("quiet",1);
    int vars=0;
    auto clause=[&](initializer_list<int> ls){for(int lit:ls)sat.add(lit);sat.add(0);};
    vector<vector<pair<int,int>>> adj(N);
    map<pair<int,int>,int> edges;
    for(int x=0;x<N;x++) for(int dir=0;dir<2;dir++){
        int y=id(x/n+(dir==0),x%n+(dir==1));
        // Inversion takes the positive edge starting at x to that starting at -y.
        int start=inversion?min(x,id(-(y/n),-(y%n))):rep[x];
        int base=1+k*(2*start+dir);
        vars=max(vars,base+k-1);
        if(x==start){
            // Optional witness hunt with two shared colors. No lower bounds.
            if(palette){
                for(int c=0;c<k;c++){
                    if((dir==0 && c>=m/2 && c<k-1) || (dir==1 && c<m/2-1))
                        clause({-base-c});
                }
            }
            for(int c=0;c<k;c++)sat.add(base+c);
            sat.add(0);
            for(int c=0;c<k;c++) for(int d=0;d<c;d++)clause({-base-c,-base-d});
        }
        edges[minmax(x,y)]=base;
        adj[x].push_back({y,base});adj[y].push_back({x,base});
    }
    // A unique shortest axial segment may have its colors named in order.
    for(int i=0;i<min(k,(m-1)/2);i++)clause({edges.at({i*n,(i+1)*n})+i});
    map<pair<int,int>,int> different;
    for(int t=0;t<N;t++){
        vector<int> q{t},dist(N,-1);dist[t]=0;
        for(size_t i=0;i<q.size();i++)for(auto [v,e]:adj[q[i]])if(dist[v]<0){
            dist[v]=dist[q[i]]+1;q.push_back(v);
        }
        for(int s=0;s<t;s++)if(rep[s]==s && dist[s]>=2){
            vector<int> path,terms;
            auto dfs=[&](auto&& go,int x)->void{
                if(x==t){
                    int z=++vars; terms.push_back(z);
                    for(int u:path)for(int v:path)if(u<v){
                        int &w=different[{u,v}];
                        if(!w){
                            w=++vars;
                            for(int c=0;c<k;c++)clause({-w,-u-c,-v-c});
                        }
                        clause({-z,w});
                    }
                    return;
                }
                for(auto [y,e]:adj[x])if(dist[y]==dist[x]-1 && find(path.begin(),path.end(),e)==path.end()){
                    path.push_back(e);go(go,y);path.pop_back();
                }
            };
            dfs(dfs,s);
            for(int z:terms)sat.add(z);
            sat.add(0);
        }
    }
    sat.limit("conflicts",budget);
    int res=sat.solve();
    cerr<<m<<'x'<<n<<" k="<<k<<" shift="<<a<<','<<b<<" limit="<<budget<<" status="<<res<<'\n';
    if(res!=10)return res==20?20:3;
    for(auto [p,v]:edges)for(int c=0;c<k;c++)if(sat.val(v+c)>0)
        cout<<p.first<<' '<<p.second<<' '<<c<<'\n';
}
