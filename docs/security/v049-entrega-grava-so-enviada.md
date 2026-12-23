---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-entrega-grava-so-enviada
commit: e6f68abaf3a299c32ebfc805a41ece4bbde690ce
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-22
---
# Review de segurança: v049-entrega-grava-so-enviada (PR 1666, E1.3418)

Gatilhos: controle do Forge (`bin/forge-check`, que grava a linha `entrega conferida`).

- ci: e6f68abaf3a299c32ebfc805a41ece4bbde690ce verde

O head 4ff7f37c só soma o parecer de review; nele, o `gh pr checks 1666` também está verde, fora a `bateria (espera parecer)`.

## Achados
- A1 (recomendado) bin/forge-check:9611 · não explorável: com o `origin` da cópia, ou um `insteadOf`, apontando para um repositório local, a entrega ainda grava (reproduzido). Já era assim antes do PR; quem escreve essa configuração já escreve na cópia, e no Forge a etapa codigo também exige o CI do PR.
- A2 (recomendado) bin/forge-check:9616 · não explorável: saída do `ls-remote` que não é UTF-8 sobe como exceção (rc 1, rastro na tela) em vez da mensagem de origin sem resposta. Nada é gravado (reproduzido). Correção opcional: tratar `UnicodeDecodeError` como leitura não conferida.

## Afrouxamento
**Afrouxamento real: não.** O código só acrescenta uma recusa antes da gravação (`bin/forge-check:13332-13342` e `:13417-13418`). Nenhuma guarda, teste ou mutante sai. `--sem-gravar`, `--so-leitura` e o head já gravado seguem como antes, e nenhum deles grava linha nova. O rótulo `afrouxa-regra` está no PR sem que o diff o peça.

## Ataques do brief: algum ainda grava?
Rodei 20 sondas do comando inteiro ou da função, em repositórios temporários com `origin` local, sem rede.

| Ataque | Grava? | O que aconteceu |
|---|---|---|
| Ref local `origin/<branch>` igualada sem envio | não | recusa: a branch não existe no origin |
| `ls-remote` sem resposta: origin sumido, sem `origin`, tempo esgotado, código de erro com saída válida | não | recusa: o origin não respondeu, mesmo com a ref local forjada |
| `ls-remote` com resposta vazia ou sha curto | não | recusa: a branch não existe no origin |
| `ls-remote` com saída que não é UTF-8 | não | exceção antes de gravar (A2) |
| `origin` trocado por um repositório local | **sim** | A1 |
| `insteadOf` na configuração da cópia ou pelo ambiente | **sim** | A1 |
| Ref que casa pela cauda (`a/refs/heads/<branch>`) ou só uma tag de mesmo nome no origin | não | só vale o nome exato em `refs/heads/` |
| Tag local com o nome da branch, no commit enviado, e a branch à frente | não | a entrega reprova |
| Origin recua antes da leitura | não | recusa: a ponta é outra |
| Origin recua, ou a branch local muda, depois da leitura | sim, o sha lido | aceitável: a linha cita o commit que era a ponta no origin na hora da leitura |
| Pedido ilegível na segunda leitura | não | exceção antes de gravar |
| Legítimo: head enviado | sim | rc 0 |

## Detalhe dos achados
**A1.** Severidade baixa. Caminho: um agente aponta o `origin` da cópia onde a entrega roda para um repositório seu, envia a branch a ele e obtém a linha sem envio ao GitHub.
- **Por que não bloqueia:** o PR não abre esse caminho, só fecha o da ref local. O ganho é pequeno: o merge depende do PR e do CI no GitHub. No Forge, a etapa `codigo` lê o PR pelo `gh` (`prova_do_ci`, `bin/forge-check:13194`), e o `gh` recusou um repositório com `origin` local quando testei. O resto vale para as outras etapas e para os projetos.
- **Barreiras vizinhas:** o hook recusa as variáveis `GIT_CONFIG_*` na linha de comando (`hooks/conformidade.py:3150`).
- **Correção mínima, se virar cartão:** na gravação, ler o origin sem a configuração reescrita e recusar URL que seja caminho local, com exceção declarada para os testes. Esforço M. Dono: `tech-lead`.

**A2.** Severidade informativa. A falha é fechada; falta só a mensagem. Esforço P. Dono: `tech-lead`.

## Versão do interpretador
As sondas rodaram só na versão da estação. A versão do CI não está instalada aqui: para ela, a prova são as 10 partes da suíte, verdes no commit revisado, que incluem os cinco testes novos. O código novo só compara textos e não usa nada que mude entre as duas. A2 e a falha de leitura do pedido não foram executados na versão do CI. Na outra versão instalada na estação as sondas não carregaram, por uma chamada antiga do próprio arquivo de teste, fora deste diff.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Usei leitura do diff, as sondas, a classe `Entrega` (19 testes, OK) e o CI do PR. O `gitleaks` não está na estação; li o diff inteiro e não há segredo nele.
