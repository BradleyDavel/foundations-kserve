import json, os, subprocess, sys, time, urllib.request, yaml

def docs(path):
    return [x for x in yaml.load_all(open(path), Loader=yaml.CSafeLoader) if isinstance(x, dict)]

def compare(a,b):
    def index(path):
        return {(x["kind"],x.get("metadata",{}).get("namespace"),x.get("metadata",{}).get("name")):x for x in docs(path)}
    a,b=index(a),index(b)
    assert a.keys()==b.keys(), (a.keys()-b.keys(),b.keys()-a.keys())
    for k,x in a.items():
        y=b[k]
        if x==y: continue
        assert k[2].startswith("envoy-gateway") or k[2].endswith(".gateway.envoyproxy.io") or (k[0]=="EnvoyProxy" and k[2]=="kserve-ingress-gateway"), k
        if k[0] in ("Role","ClusterRole"): assert x["rules"]==y["rules"], k
        if k[0] in ("RoleBinding","ClusterRoleBinding"): assert (x["roleRef"],x["subjects"])==(y["roleRef"],y["subjects"]),k
    print("Preserved all %d identities and exact RBAC" % len(a))
    proxy=[x for k,x in b.items() if k[0]=="EnvoyProxy" and k[2]=="kserve-ingress-gateway"][0]
    assert proxy["spec"]["provider"]["kubernetes"]["envoyDeployment"]["container"]["image"]=="docker.io/envoyproxy/envoy:distroless-v1.38.9"

def crds(path):
    data=[x for x in docs(path) if x["kind"]=="CustomResourceDefinition" and x["spec"]["group"] in ("inference.networking.k8s.io","inference.networking.x-k8s.io")]
    assert any(x["metadata"]["name"]=="inferencepools.inference.networking.k8s.io" for x in data)
    print(yaml.safe_dump_all(data))

def fixture(path):
    data=[x for x in docs(path) if x["kind"]!="InferenceObjective"]
    for x in data:
        if x["kind"]=="Deployment":
            for c in x["spec"]["template"]["spec"]["containers"]:
                if c["name"]=="epp":
                    c["image"]="registry.k8s.io/gateway-api-inference-extension/epp:v1.5.0"
                if c["image"].startswith("docker.io/envoyproxy/ai-gateway-testupstream:"):
                    c["image"]="docker.io/envoyproxy/ai-gateway-testupstream:v1.0.0@sha256:ee4094a90486caabf43c1ce9abe00259791e257125a10bce1c5807c17ddbb447"
    parent={"group":"gateway.networking.k8s.io","kind":"Gateway","name":"kserve-ingress-gateway","namespace":"kserve"}
    pool={"group":"inference.networking.k8s.io","kind":"InferencePool","name":"mistral"}
    data.append({"apiVersion":"aigateway.envoyproxy.io/v1beta1","kind":"AIGatewayRoute","metadata":{"name":"envoy-validate"},"spec":{"parentRefs":[parent],"rules":[{"matches":[{"headers":[{"type":"Exact","name":"x-ai-eg-model","value":"mistral:latest"}]}],"backendRefs":[pool]}]}})
    data.append({"apiVersion":"gateway.networking.k8s.io/v1","kind":"HTTPRoute","metadata":{"name":"envoy-direct"},"spec":{"parentRefs":[parent],"hostnames":["direct.example.invalid"],"rules":[{"backendRefs":[pool]}]}})
    print(yaml.safe_dump_all(data))

def kub(*a):
    return subprocess.check_output(["kubectl",*a],text=True)
def probe(phase):
    label="gateway.envoyproxy.io/owning-gateway-name=kserve-ingress-gateway,gateway.envoyproxy.io/owning-gateway-namespace=kserve"
    def request(host, headers):
        body=json.dumps({"model":"mistral:latest","messages":[{"role":"user","content":"hello"}]}).encode()
        req=urllib.request.Request("http://127.0.0.1:18080/v1/chat/completions", data=body,headers={"Host":host,"Content-Type":"application/json",**headers})
        with urllib.request.urlopen(req,timeout=15) as r:
            payload=json.load(r)
            assert r.status==200 and isinstance(payload.get("choices"),list) and len(payload["choices"])>0, payload
    deadline=time.monotonic()+480
    while time.monotonic()<deadline:
        try:
            deps=json.loads(kub("get","deployment","-n","envoy-gateway-system","-l",label,"-o","json"))["items"]
            assert len(deps)==1
            dp=deps[0]; name=dp["metadata"]["name"]
            subprocess.check_call(["kubectl","rollout","status","deployment/"+name,"-n","envoy-gateway-system","--timeout=60s"])
            if phase=="candidate":
                containers=dp["spec"]["template"]["spec"]["containers"]
                assert any(c["name"]=="envoy" and c["image"].endswith("distroless-v1.38.9") for c in containers)
                ctrl=json.loads(kub("get","deployment","envoy-gateway","-n","envoy-gateway-system","-o","json"))
                assert any(c["image"].endswith("gateway:v1.8.6") for c in ctrl["spec"]["template"]["spec"]["containers"])
            svcs=json.loads(kub("get","service","-n","envoy-gateway-system","-l",label,"-o","json"))["items"]
            assert len(svcs)==1
            service=svcs[0]["metadata"]["name"]
            with subprocess.Popen(["kubectl","port-forward","-n","envoy-gateway-system","svc/"+service,"18080:80"],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL) as p:
                try:
                    time.sleep(3)
                    request("ai.example.invalid",{"x-ai-eg-model":"mistral:latest"})
                    request("direct.example.invalid",{})
                    print(phase, "AI Gateway and HTTPRoute real InferencePool traffic succeeded")
                    return
                finally: p.terminate()
        except Exception as e: print("Waiting",repr(e),flush=True);time.sleep(5)
    raise RuntimeError(phase+" traffic never succeeded")

{"compare":compare,"crds":crds,"fixture":fixture,"probe":probe}[sys.argv[1]](*sys.argv[2:])
