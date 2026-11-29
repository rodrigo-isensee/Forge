---
id: R-TETO
titulo: Teto de recursos da máquina
verificada_por: hooks `agentes` e `pesado`; revisão
---
# R-TETO: Teto de recursos da máquina

Propósito: texto único desta regra; os outros arquivos citam o ID. Público: todo o time.

Revisar em: 2027-01-07
Medida: 121 linhas FLAKY e 7 falhas de envio por carga (estudo 0.43.1)

Teto de recursos da máquina (obrigatório), calculado na hora (dono, 2026-11-06).
- **teto de agentes adaptativo** (somando todos os pedidos): o único limite é a memória livre; dispara enquanto ela passa do piso (`piso_memoria_gb` em `.forge/config.json`, padrão 2 GB). Sem trava por load nem número fixo. O hook `agentes` aplica a conta (ADR 0003); o arquivo fixa, limita ou reparte o teto entre projetos.
- O teto nunca relaxa as regras abaixo; agente extra faz trabalho leve (discovery, docs, revisão).
- **tarefas pesadas pelo semáforo da carga** (ordem do dono, 2026-11-28 21:44: o semáforo espera e nunca falha): testes E2E e de banco, build de produção, `docker compose up`, teste de carga. Uma por projeto; entre projetos, a seguinte entra só com load1/nproc < 0,75 e memória livre acima do piso mais 4 GB, 15 s depois da anterior. Quem não entra espera na fila até o teto (240 s) e, vencido, roda com aviso, sem a vez: o teto nunca recusa. A suíte inteira entra pelo mesmo semáforo. A do merge roda no CI (`R-QA`); o envio local não roda teste. Exceção (dono, 2026-11-10): `suite-partes.py --duas-partes` junta as 2 partes só com load1 < nproc e memória sobre o piso. Reverter se passar de 21 FLAKY em 7 dias.
- Containers e servidores parados ao fim da etapa.
