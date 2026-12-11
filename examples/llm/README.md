# Shared hostname model example

This chart can serve one base model with several compatible LoRA adapters.
Each adapter can support a different use case.
Requests select the base model or an adapter through the `model` field.
Sharing the loaded base model can reduce GPU memory use and inference costs.
Actual savings depend on traffic, adapter size, and latency requirements.

The example below uses two separate model workloads to demonstrate shared Gateway routing.

Both models use one hostname and one API endpoint.
Set the request body's `model` field to select the workload.
Each model has a unique API name.

```mermaid
flowchart LR
  H[llm-api.internal.foundations.cloud] --> E[Envoy proxy]
  E -->|model: example-model-one| A[Model one]
  E -->|model: example-model-two| B[Model two]
```

Both models accept requests at:

```text
http://<shared-gateway-host>/v1/chat/completions
```

## Select a model

Use the shared hostname and set `model` in the JSON body:

```shell
curl 'http://<shared-gateway-host>/v1/chat/completions' \
  -H 'Content-Type: application/json' \
  -d '{
    "model": "example-model-one",
    "messages": [{"role": "user", "content": "Explain Kubernetes in one sentence."}]
  }'
```

Set `model` to `example-model-two` to select the second workload.
Keep the same hostname and path.

## Releases and routes

[deploy/helmfile.yaml](deploy/helmfile.yaml) defines both releases in namespace `llm-examples`.
Each release creates one `LLMInferenceService` and one `AIGatewayRoute`.
Both routes attach to `kserve/kserve-ingress-gateway` on listener `http`.
The platform provides the shared Gateway and load balancer.

| Request `model` | Model release | Shared Gateway |
| --- | --- | --- |
| `example-model-one` | `example-model-one` | `kserve/kserve-ingress-gateway` |
| `example-model-two` | `example-model-two` | `kserve/kserve-ingress-gateway` |

Envoy AI Gateway reads the request's `model` field and sets the `x-ai-eg-model` header.
Each `AIGatewayRoute` matches its model name through this header.
The selected route sends the request to its model's `InferencePool`.
KServe creates the pool when the model's router scheduler is enabled.

Both releases use the public [Qwen3-4B-Instruct-2507 model](https://huggingface.co/Qwen/Qwen3-4B-Instruct-2507).
They run as separate workloads with different API names.
Each workload requests one GPU.

## Configuration

[deploy/chart/models/example.yaml](deploy/chart/models/example.yaml) defines the model settings and shared Gateway reference.
The second release overrides the deployment name and request model name.
Use unique request model names for releases that share the Gateway.

The example uses the namespace's `default` service account for public model downloads.
Set `serviceAccount.name` to an existing account when the model needs private storage access.
Match the node selector and tolerations to your GPU nodes.

The shared Gateway must allow routes from namespace `llm-examples`.
The platform's current Gateway allows routes from all namespaces.

The chart retains optional LoRA adapters and queued HTTP autoscaling.
Add names and model URIs under `lora.adapters` to register adapter API names.
Set `autoscaling.enabled: true` to use the platform's shared KEDA HTTP interceptor.
The chart then creates the model's queue route and scaling policy.
These options keep the same shared hostname and Gateway.
