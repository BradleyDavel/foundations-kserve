<p align="center">
  <img src="docs/assets/foundations-brick.webp" width="148" alt="Foundations">
</p>

<h1 align="center">FOUNDATIONS · KServe</h1>

<p align="center">A shared Kubernetes inference platform for standard models and LLMs.</p>

<p align="center">
  <a href="#configure-the-platform"><img src="https://img.shields.io/badge/Inference-KServe-315087?style=flat-square" alt="Inference · KServe"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-green?style=flat-square" alt="MIT license"></a>
</p>

<p align="center">
  <strong>English</strong> &nbsp;·&nbsp; <a href="docs/README.es.md">Español</a> &nbsp;·&nbsp; <a href="docs/README.fr.md">Français</a> &nbsp;·&nbsp; <a href="docs/README.pt-BR.md">Português (Brasil)</a> &nbsp;·&nbsp; <a href="docs/README.zh-CN.md">简体中文</a>
</p>

<p align="center">
  <a href="#configure-the-platform">Configure the platform</a> &nbsp;·&nbsp; <a href="#model-example">Model example</a> &nbsp;·&nbsp; <a href="#contributing">Contributing</a>
</p>

## Purpose

Use this repository to install a shared KServe platform.
It supports standard `InferenceService` workloads and `LLMInferenceService` workloads.
The KServe charts use version `v0.21.0`.

Deploy model workloads separately.
Create their routes and scaling settings in each model release.

This platform supports serving one base model with several compatible LoRA adapters.
Each adapter can support a different use case.
Requests select the base model or an adapter through the `model` field.
Sharing the loaded base model can reduce GPU memory use and inference costs.
Actual savings depend on traffic, adapter size, and latency requirements.

## Components

Helmfile installs each component as a separate Helm release.
It uses release dependencies to control the installation order.

| Component | Purpose |
| --- | --- |
| cert-manager | Manage certificates for Kubernetes components. |
| KServe CRDs and controllers | Define and manage inference workloads. |
| KServe runtime configurations | Provide serving runtimes and LLM configuration presets. |
| Envoy Gateway | Configure the Envoy proxies through Gateway API resources. |
| Envoy AI Gateway | Add AI routing functions to Envoy Gateway. |
| KEDA and its HTTP and OpenTelemetry add-ons | Provide scaling components for model workloads. |
| OpenTelemetry Operator | Manage OpenTelemetry collectors. |
| LeaderWorkerSet | Manage workloads with leader and worker pods. |
| NVIDIA device plugin | Make GPU resources available to Kubernetes workloads. |
| Karpenter NodePool | Define the GPU nodes for model workloads. |

The HTTP add-on provides a shared request queue.
A model release must configure its routes and scaling to use this queue.

## Traffic flow

### Request traffic

```mermaid
flowchart LR
  CLIENT[Private client] --> NLB[Internal AWS NLB]
  NLB --> PROXY[Envoy proxy]
  PROXY -->|Direct model route| MODEL[Model workload]
  PROXY -->|Queue route| QUEUE[KEDA HTTP interceptor]
  QUEUE --> MODEL
```

One shared Gateway exposes the model routes.
Each model release attaches its routes to this Gateway.
The queue route applies only to model releases that configure it.
Both routes use the same NLB entry point.

The NLB uses the internal scheme.
Clients need a network path to the NLB.
The default hostname is `llm-api.internal.foundations.cloud`.
Replace this hostname with one that you control.
Configure ExternalDNS separately if you use the hostname annotation.

The NLB TCP listener uses a 900-second idle timeout.
This setting allows a connection to wait while a model starts.
Check the complete request path for timeouts during model startup.

### Controller configuration

```mermaid
flowchart LR
  MODEL_SETTINGS["Model settings<br/>source, GPU, scaling"] --> KSERVE["KServe controller"]
  KSERVE --> MODEL["Running model"]
  ROUTE_SETTINGS["Route settings<br/>hostname, path, model"] --> ENVOY["Envoy Gateway<br/>+ Envoy AI Gateway"]
  ENVOY --> PROXY["Envoy proxy<br/>configured to reach the model"]
```

KServe creates the model workload from its `InferenceService` or `LLMInferenceService` resource.
The Envoy controllers configure the proxy from the model routes.

## Configure the platform

The bundled KEDA 2.21 chart targets [Kubernetes 1.34–1.36](https://keda.sh/docs/2.21/operate/cluster/). Verify the server version before upgrading KEDA. Users of bound service-account tokens should configure explicit token audiences as described in the [KEDA upgrade notes](https://github.com/kedacore/keda/releases/tag/v2.21.0).

Edit [deploy/values.yaml](deploy/values.yaml) before deployment.

Review these settings:

| Setting | Action |
| --- | --- |
| `gateway.service.annotations` | Set the hostname and load balancer options. |
| `gateway.deployment` | Set Envoy replica counts and resource requests. |
| `karpenter.nodePool` | Set the node class, instance types, taints, and limits. |
| `nvidia-device-plugin` | Match its node selectors, affinity, and tolerations to the GPU nodes. |
| Component resource settings | Set requests and limits for the target environment. |

The default configuration uses small resource requests and single replicas for several components.
Review availability and capacity before you use it in production.

The full Helmfile enables all listed releases, including the Karpenter NodePool.
The `enabled: false` settings in the base values file do not disable these releases.
Adjust the Helmfile release list when you need a different set of components.
Check for existing shared controllers before you install another release.

## Use another cloud

Keep Envoy Gateway and replace the AWS load balancer settings with the target provider settings.
Check private access, health checks, streaming, and request timeouts.

Adapt the Karpenter NodePool configuration or replace its Helmfile release.
Configure GPU nodes through the target cloud.
Update the NVIDIA device plugin settings to match those nodes.
Configure model storage access through the target cloud's workload identity system.

## Model example

[examples/llm](examples/llm) contains a model chart and two Helmfile releases.
Each release creates its own model workload and route.
Both routes attach to the same `kserve/kserve-ingress-gateway` Gateway.

## Repository files

| Path | Purpose |
| --- | --- |
| [deploy/Chart.yaml](deploy/Chart.yaml) | Define the umbrella chart and dependency versions. |
| [deploy/Chart.lock](deploy/Chart.lock) | Record the resolved dependency versions. |
| [deploy/charts](deploy/charts) | Store the dependency packages. |
| [deploy/helmfile.yaml](deploy/helmfile.yaml) | Define the releases and their installation order. |
| [deploy/values.yaml](deploy/values.yaml) | Configure the platform components. |
| [deploy/templates](deploy/templates) | Define the shared Gateway and GPU NodePool resources. |
| [examples/llm](examples/llm) | Show two model releases that use the shared Gateway. |

## License

This project uses the [MIT License](LICENSE).
See [third-party notices](THIRD_PARTY_NOTICES.md) for the bundled chart licenses.

## Update dependencies

Set dependency versions in `deploy/Chart.yaml`, then run from the repository root:

```shell
helm dependency update deploy
```

This updates `deploy/charts` and regenerates `deploy/Chart.lock`.

## Contributing

Pull requests are welcome. Describe what changes and how you verified it. [Browse pull requests and start a new one](https://github.com/BradleyDavel/foundations-kserve/pulls).
