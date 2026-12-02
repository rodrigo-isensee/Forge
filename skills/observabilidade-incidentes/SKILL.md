---
name: observabilidade-incidentes
description: Logs, métricas, alertas e roteiro de incidente do projeto. Mantida pelo devops-engineer; use ao desenhar ou revisar como o sistema avisa que está mal e como o time reage.
---

# Observabilidade e incidentes

Dono: o `devops-engineer`. Documente no projeto. Sem dado pessoal nem segredo em log, métrica ou alerta.

## Logs
- Uma linha estruturada por evento (campos nomeados): nível, hora, id da requisição e resultado.
- Registre o que decide a investigação: entrada rejeitada, chamada externa falha, mudança de estado; nunca senha, token, documento ou corpo de requisição.

## Métricas e alertas
- Quatro sinais: erro, latência, tráfego e saturação (CPU, memória, disco, fila).
- Alerta só para o que pede ação humana agora, com significado, impacto e primeiro passo. Ignorado duas vezes, vira ajuste ou sai.
- Saúde simples (`/saude` ou equivalente), usada pelo ambiente e pelo deploy.

## Uso do produto
- `evento=uso` sem id da requisição nem hora (só o dia), com os campos permitidos de `docs/devops/uso.md`.

## Roteiro de incidente
1. **Detectar e declarar:** quem viu abre o registro com hora e sintoma.
2. **Conter:** reverter a última entrega (`ci-cd`, `rollback.passos`) antes da causa.
3. **Comunicar:** o Jarvis avisa a pessoa em linguagem simples: o que está afetado e quando volta.
4. **Corrigir e confirmar** pelo mesmo sinal que alertou.
5. **Registrar em até 2 dias** na retrospectiva: linha do tempo, causa, o que faltou para detectar antes e uma ação com dono. Sem culpa de pessoa.

Vazamento ou acesso indevido vai também ao `security-engineer`; monitoramento pago passa pelo `R-CUSTO`.
