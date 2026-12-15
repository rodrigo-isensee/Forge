---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-decisao-negocio-textos
commit: c5275823ab4f2d598e0f0673917fd6190e3f8c21
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-15
---
# Review de segurança: v049, decisão de negócio só com o dono, volta 1 (PR 1505)

Etapa E1.2318. Revalidação só do delta (`forge-check parecer delta`, b51062d3..17c99081). Lidos inteiros no diff os três arquivos do domínio: `docs/regras/R-REVIEW.md`, `docs/regras/R-SEGURANCA.md` e `skills/briefs-e-conferencia/autor-ate-o-merge.md`. A rodada anterior está no git, no parecer do commit b51062d3.

## Gatilhos
Gatilhos: controles do Forge (`docs/regras/`), dados pessoais (LGPD)

## Achados anteriores
- A1 (recomendado): **resolvido.** Em `docs/regras/R-SEGURANCA.md:15`, a classe `(negocio)` passou a valer só para a sugestão de privacidade sem ataque, com a citação `R-REVIEW`. É a correção mínima pedida e o texto da decisão do dono de 2026-12-15 07:54. A mudança de privacidade já presente no diff sai da exceção e segue a `R-REVIEW`. O eval `PrivacidadeSemAtaqueNaSeguranca` (`tests/evals/test_erros_por_papel.py`) fixa a frase nova.

## Delta conferido
- `R-SEGURANCA:15`: o corte da origem "(dono, 28/11)" não perde a decisão. A regra do recomendado aberto por `não explorável:` continua no texto e segue guardada por `NAO_EXPLORAVEL` (`tests/test_achado_teto_doc.py:100-104`) e por `tests/test_jarvis_nucleo.py:166-170`, cujo comentário ainda leva a data da decisão. "quando" virou "ou é" e a disjunção ficou. O resto da linha não mudou: gatilho, `hooks/`, `PROTEGIDOS`, `explorável: S<n>` e `critério mudou:`. Na linha 12, o "também" saiu e a classe C continua pedindo o parecer.
- `R-REVIEW:15`: o negócio no diff só reprova quando não há decisão do dono. Isso segue a `R-DECISAO`. Nenhum agente grava a decisão (o hook barra), então não há caminho de ataque. Segurança com gatilho continua bloqueante pela `R-SEGURANCA`. O eval prende a condição à linha do `(negocio)`. Em `R-REVIEW:12`, "no fim" no lugar de "no fim da implementação" não muda o sentido.
- `autor-ate-o-merge.md:10`: o recomendado de review e de QA passa a seguir a `R-REVIEW` (linha 14). É o que dizem as decisões do dono de 2026-12-14 23:38 e de 2026-12-15 07:54. A entrada do recomendado de segurança por `--incluir` e a exceção `não explorável:` não mudaram. O dicionário `CARTAO` foi atualizado e ganhou um `assertNotIn` do texto antigo.

## Achados

## Sondas

## Riscos aceitos e ferramentas
Sem risco aceito. O afrouxamento tem decisão do dono (2026-12-15 07:54). O rótulo `afrouxa-regra` foi autorizado às 07:59, para depois das revisões. A catraca está vermelha só pelo teste renomeado (`AprovadoSegueRecomendadoSeparado`), que espera esse rótulo.

O CI do c5275823 ficou vermelho só em `AntiDuplicacao.test_regra_so_na_fonte`, causado por texto de regra copiado em `docs/reviews/v049-decisao-negocio-textos.md`. O descendente 17c99081 difere dele só em `docs/reviews/` e `docs/qa/` e está com o CI verde: suíte 10/10, instalação, mutação da spec do diff, bateria (pareceres, passos, verificações longas) e árvore provada.

Ferramentas: leitura estática do delta. A varredura de segredos não se aplica (só texto, sem forma de chave).
- ci: c5275823ab4f2d598e0f0673917fd6190e3f8c21 verde via 17c990819126f6d54f3d2d91c23246760453704b
