<p align="center">
  <img src="assets/foundations-brick.webp" width="148" alt="Foundations">
</p>

<h1 align="center">FOUNDATIONS · KServe</h1>

<p align="center">Una plataforma compartida de inferencia en Kubernetes para modelos estándar y LLM.</p>

<p align="center">
  <a href="../README.md#configure-the-platform"><img src="https://img.shields.io/badge/Inference-KServe-315087?style=flat-square" alt="Inference · KServe"></a>
  <a href="../LICENSE"><img src="https://img.shields.io/badge/License-MIT-green?style=flat-square" alt="MIT license"></a>
</p>

<p align="center">
  <a href="../README.md">English</a> &nbsp;·&nbsp; <strong>Español</strong> &nbsp;·&nbsp; <a href="README.fr.md">Français</a> &nbsp;·&nbsp; <a href="README.pt-BR.md">Português (Brasil)</a> &nbsp;·&nbsp; <a href="README.zh-CN.md">简体中文</a>
</p>

## Arquitectura

La plataforma instala KServe y Envoy Gateway con Helmfile. Admite `InferenceService` y `LLMInferenceService`. En AWS, un NLB interno recibe el tráfico y Envoy lo dirige al modelo o, si la release lo configura, a una cola de KEDA. Cada modelo tiene su propia release con rutas y escalado.

## Primeros pasos

1. Revisa las releases y dependencias de [`deploy/helmfile.yaml`](../deploy/helmfile.yaml). Comprueba si ya hay controladores compartidos en el clúster.
2. Ajusta [`deploy/values.yaml`](../deploy/values.yaml) para tu entorno. Revisa el nombre de host y el balanceador, las réplicas y los recursos de Envoy, el NodePool de Karpenter y el plugin de NVIDIA.
3. Usa el [ejemplo de LLM](../examples/llm/README.md) para desplegar dos releases de modelo en el mismo Gateway. Envía las solicitudes a `/v1/chat/completions` y selecciona el modelo mediante el campo `model`.

Para [usar otro proveedor de nube](../README.md#use-another-cloud), adapta el balanceador privado, los nodos GPU y el acceso al almacenamiento de modelos. Revisa los tiempos de espera de toda la ruta de red si el modelo arranca bajo demanda.

[Documentación completa en inglés](../README.md)

## Contribuir

Las contribuciones son bienvenidas. Describe el cambio y cómo lo comprobaste. [Abrir una solicitud de cambios](https://github.com/BradleyDavel/foundations-kserve/pulls).
