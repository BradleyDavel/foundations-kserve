<p align="center">
  <img src="assets/foundations-brick.webp" width="148" alt="Foundations">
</p>

<h1 align="center">FOUNDATIONS · KServe</h1>

<p align="center">Uma plataforma compartilhada de inferência no Kubernetes para modelos padrão e LLMs.</p>

<p align="center">
  <a href="../README.md#configure-the-platform"><img src="https://img.shields.io/badge/Inference-KServe-315087?style=flat-square" alt="Inference · KServe"></a>
  <a href="../LICENSE"><img src="https://img.shields.io/badge/License-MIT-green?style=flat-square" alt="MIT license"></a>
</p>

<p align="center">
  <a href="../README.md">English</a> &nbsp;·&nbsp; <a href="README.es.md">Español</a> &nbsp;·&nbsp; <a href="README.fr.md">Français</a> &nbsp;·&nbsp; <strong>Português (Brasil)</strong> &nbsp;·&nbsp; <a href="README.zh-CN.md">简体中文</a>
</p>

## Arquitetura

A plataforma instala KServe e Envoy Gateway com Helmfile. Ela aceita `InferenceService` e `LLMInferenceService`. Na AWS, um NLB interno recebe o tráfego e o Envoy o direciona ao modelo ou a uma fila do KEDA quando a release configura essa opção. Cada modelo tem sua própria release, com rotas e escalabilidade.

## Primeiros passos

1. Confira as releases e dependências em [`deploy/helmfile.yaml`](../deploy/helmfile.yaml). Verifique se o cluster já possui controladores compartilhados.
2. Ajuste [`deploy/values.yaml`](../deploy/values.yaml) para o seu ambiente. Revise o nome de host, o balanceador de carga, as réplicas e os recursos do Envoy, o NodePool do Karpenter e o plugin da NVIDIA.
3. Use o [exemplo de LLM](../examples/llm/README.md) para implantar duas releases de modelo no mesmo Gateway. Envie as solicitações para `/v1/chat/completions` e selecione o modelo pelo campo `model`.

Para [usar outro provedor de nuvem](../README.md#use-another-cloud), adapte o balanceador privado, os nós com GPU e o acesso ao armazenamento dos modelos. Revise os tempos limite de toda a rota de rede se o modelo iniciar sob demanda.

[Documentação completa em inglês](../README.md)

## Contribuir

Contribuições são bem-vindas. Descreva a mudança e como você a verificou. [Abrir um pull request](https://github.com/BradleyDavel/foundations-kserve/pulls).
