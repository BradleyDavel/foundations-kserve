<p align="center">
  <img src="assets/foundations-brick.webp" width="148" alt="Foundations">
</p>

<h1 align="center">FOUNDATIONS · KServe</h1>

<p align="center">适用于标准模型和大语言模型的共享 Kubernetes 推理平台。</p>

<p align="center">
  <a href="../README.md#configure-the-platform"><img src="https://img.shields.io/badge/Inference-KServe-315087?style=flat-square" alt="Inference · KServe"></a>
  <a href="../LICENSE"><img src="https://img.shields.io/badge/License-MIT-green?style=flat-square" alt="MIT license"></a>
</p>

<p align="center">
  <a href="../README.md">English</a> &nbsp;·&nbsp; <a href="README.es.md">Español</a> &nbsp;·&nbsp; <a href="README.fr.md">Français</a> &nbsp;·&nbsp; <a href="README.pt-BR.md">Português (Brasil)</a> &nbsp;·&nbsp; <strong>简体中文</strong>
</p>

## 架构

平台使用 Helmfile 安装 KServe 和 Envoy Gateway，支持 `InferenceService` 和 `LLMInferenceService`。在 AWS 上，内网 NLB 接收流量。Envoy 将流量直接转发给模型，或在对应的模型 release 配置了队列时转发给 KEDA。各模型独立发布，并各自配置路由和扩缩容。

## 快速开始

1. 查看 [`deploy/helmfile.yaml`](../deploy/helmfile.yaml) 中的各项 release 及其依赖，确认集群中是否已有共享控制器。
2. 按环境调整 [`deploy/values.yaml`](../deploy/values.yaml)。检查主机名、负载均衡器、Envoy 副本数及资源、Karpenter NodePool 和 NVIDIA 设备插件配置。
3. 使用 [LLM 示例](../examples/llm/README.md) 将两个模型 release 部署到同一个 Gateway。向 `/v1/chat/completions` 发送请求，通过 `model` 字段选择模型。

[使用其他云服务商](../README.md#use-another-cloud)时，请调整私有负载均衡、GPU 节点和模型存储访问配置。若模型需要按需启动，请检查整条请求链路的超时设置。

[完整英文文档](../README.md)

## 参与贡献

欢迎贡献。请说明改动内容以及你是如何验证的。 [提交拉取请求](https://github.com/BradleyDavel/foundations-kserve/pulls).
