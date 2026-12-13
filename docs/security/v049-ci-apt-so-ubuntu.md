---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-ci-apt-so-ubuntu
commit: bd53cb5d8688e169dacb6f9767495c984704c5a2
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-12
---
# Review de segurança: v049-ci-apt-so-ubuntu (E1.1720, PR 1422)

Gatilhos: workflow de CI (`.github/workflows/ci.yml`), controle do Forge (o título pede o rótulo afrouxa-regra).

## O que mudou
Intervalo `13b03f58..bd53cb5d`: em `.github/workflows/ci.yml:112` e `:357` (passo do uutils dos jobs `rapida-partes-doze` e `partes-doze`), o `apt-get update` passa a ler só `/etc/apt/sources.list.d/ubuntu.sources` (`Dir::Etc::sourceparts=/dev/null` corta as fontes de terceiros da imagem do runner). Mais o fragmento do changelog e a classe `AptDoUutilsSoUbuntu` (`tests/test_ci_workflow.py:524`).

## Há afrouxamento real de controle?
Não. Conferido:
- **Falha fechada mantida:** `set -euo pipefail` segue antes do update (`ci.yml:109`, `:354`); update que falha reprova o passo antes do install (`test_a1_update_que_falha_reprova_o_passo`, `tests/test_ci_workflow.py:555`, roda o `run` real com `apt-get` falso saindo 100). O install (`:113`, `:358`), o `[ -x "$alvo" ]` e as conferências do `env -a` ficam iguais (`test_a4`, `:574`).
- **Verificação de assinatura intacta:** a opção só escolhe quais fontes ler; não há `trusted=yes`, `--allow-unauthenticated`, `AllowInsecureRepositories` nem chave nova. O arquivo de fontes do Ubuntu da imagem traz a própria chave de assinatura; o apt segue exigindo o `Release` assinado.
- **Superfície menor, não maior:** antes o update também baixava índices de repositórios de terceiros da imagem; agora só os do Ubuntu. Nenhuma URL, repositório ou chave nova (`test_a3_sem_repositorio_novo_nem_url`, `:568`). As duas ocorrências são idênticas (`test_a2`, `:564`).
- **Permissões e segredos:** o diff não toca `permissions:`, segredos, ações nem gatilhos do workflow.
- **Falha que deixa de derrubar:** só a indisponibilidade de repositório de terceiros que o passo não usa; não é controle de segurança nem portão do Forge. Se o arquivo de fontes do Ubuntu sumir numa imagem futura, o install não acha os pacotes e o passo reprova (fecha, não abre).

O rótulo afrouxa-regra é pedido por tocar `ci.yml`, sem afrouxamento real: a decisão de rotular é do dono (`R-CONFORMIDADE`, `R-DECISAO`).

## Riscos aceitos e ferramentas
Nenhum risco aceito. Suíte: CI do bd53cb5d verde (run 49035205034, `headSha` bd53cb5d, conclusão success: suíte 1-10, bateria pareceres, passos, python 3.14, verificações longas, instalação, catraca conferência, teto de pulados, árvore já provada); só `bateria (espera parecer)` e `catraca (espera rótulo)` aguardam este parecer e o rótulo do dono. O passo alterado rodou verde no CI nas duas partes, o que prova o arquivo de fontes na imagem atual.
- ci: bd53cb5d8688e169dacb6f9767495c984704c5a2 verde

Ferramentas: leitura do diff e do passo inteiro, `tests.test_ci_workflow.AptDoUutilsSoUbuntu` local no bd53cb5d (6 testes OK). Faltaram no ambiente as ferramentas de varredura de segredo e de workflow (lacuna registrada; o diff não traz segredo nem ação nova).
