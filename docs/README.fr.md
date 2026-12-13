<p align="center">
  <img src="assets/foundations-brick.webp" width="148" alt="Foundations">
</p>

<h1 align="center">FOUNDATIONS · KServe</h1>

<p align="center">Une plateforme d’inférence Kubernetes partagée pour les modèles standard et les LLM.</p>

<p align="center">
  <a href="../README.md#configure-the-platform"><img src="https://img.shields.io/badge/Inference-KServe-315087?style=flat-square" alt="Inference · KServe"></a>
  <a href="../LICENSE"><img src="https://img.shields.io/badge/License-MIT-green?style=flat-square" alt="MIT license"></a>
</p>

<p align="center">
  <a href="../README.md">English</a> &nbsp;·&nbsp; <a href="README.es.md">Español</a> &nbsp;·&nbsp; <strong>Français</strong> &nbsp;·&nbsp; <a href="README.pt-BR.md">Português (Brasil)</a> &nbsp;·&nbsp; <a href="README.zh-CN.md">简体中文</a>
</p>

## Architecture

La plateforme installe KServe et Envoy Gateway avec Helmfile. Elle prend en charge les ressources `InferenceService` et `LLMInferenceService`. Sur AWS, le trafic arrive sur un NLB interne. Envoy le dirige vers le modèle ou vers une file KEDA si la release du modèle l’active. Chaque modèle a sa propre release, avec ses routes et ses paramètres de mise à l’échelle.

## Démarrage

1. Vérifiez les releases et leurs dépendances dans [`deploy/helmfile.yaml`](../deploy/helmfile.yaml). Repérez les contrôleurs partagés déjà présents dans le cluster.
2. Adaptez [`deploy/values.yaml`](../deploy/values.yaml) à votre environnement. Vérifiez le nom d’hôte, l’équilibreur de charge, les réplicas et les ressources d’Envoy, le NodePool Karpenter et le plugin NVIDIA.
3. Utilisez [l’exemple LLM](../examples/llm/README.md) pour déployer deux releases de modèle sur le même Gateway. Envoyez les requêtes à `/v1/chat/completions` et sélectionnez le modèle via le champ `model`.

Pour [utiliser un autre fournisseur cloud](../README.md#use-another-cloud), adaptez l’équilibreur privé, les nœuds GPU et l’accès au stockage des modèles. Si un modèle démarre à la demande, vérifiez les délais d’expiration sur l’ensemble du trajet réseau.

[Documentation complète en anglais](../README.md)

## Contribuer

Les contributions sont les bienvenues. Décrivez le changement et comment vous l’avez vérifié. [Ouvrir une pull request](https://github.com/BradleyDavel/foundations-kserve/pulls).
