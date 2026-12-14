---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-fechar-diz-pronto
commit: 0d35fb594f23e1c29c55f6a72a63669471d5f3c1
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-14
---
# Review de segurança: v049 (PR 1479, registro do rascunho que vira pronto, E1.2125)

1ª rodada, head 0d35fb59 (`gh pr view 1479` deu o mesmo head, ainda rascunho, sem rótulo). Li o diff inteiro contra a develop (base b393a0a6): `bin/forge-fechar` (uma linha), `tests/test_fechar_rascunho.py`, `tests/mutantes/v049-fechar-diz-pronto.json` e o fragmento do changelog. CI do head: suíte 1 a 10, instalação, bateria (pareceres, passos, verificações longas, suíte verde) e catraca verdes; só `bateria (espera parecer)` pendente, que espera este parecer.

- ci: 0d35fb594f23e1c29c55f6a72a63669471d5f3c1 verde

Contagem por severidade: crítica 0, alta 0, média 0, baixa 0, informativa 1. Veredito: aprovado.

## Gatilhos
Gatilhos: script do fechamento no caminho da junção (merge na develop, `R-FLUXO`), saída do registro do passo 6

## Achados

## Sondas

## Detalhe dos achados
**Ataque 1 (a linha nova vaza algo?): não vaza.** `bin/forge-fechar:2732` interpola só dois valores, ambos validados antes: `pr_n`, número do PR, preso a `^[0-9]{1,9}$` no reuso (`:2558`) ou extraído da URL pela mesma forma na criação (`:2568`); e `remoto_sha`, o head lido no passo 2 e exigido igual ao conferido (`:2536`), cortado em 12 caracteres hexadecimais. Nenhum token, URL, título, corpo, nome de branch ou outro texto controlável pelo autor do PR entra na linha; ela vai ao stdout como os demais registros do script. Sem caminho de ataque.

**Ataque 2 (muda ordem, rc ou passo?): não muda.** A linha fica entre a leitura da catraca (`:2730-2731`) e o `gh pr ready` (`:2733`), sem tocar `catraca_lida`, `catraca_antes` nem `mesclado_por`; não há chamada nova de `gh` nem de `git`, nem passo novo. Com `set -euo pipefail` (`:134`), as duas variáveis já estão definidas nesse ramo (`pr_n` no passo 3, `remoto_sha` no passo 2), então o `-u` não dispara; o `echo` só falharia com o stdout fechado, condição que já derruba os registros anteriores do mesmo fluxo (`:2563`, `:2570`), logo não há modo novo de falha nem rc novo. O teste existente segue prendendo a ordem checks, pronto, merge (`tests/test_fechar_rascunho.py:38-43`), e o novo confere a linha antes dele (`:37`); sem rascunho, nenhum pronto, nenhuma linha e um merge só (`:45-53`). shellcheck: zero avisos na base e no head.

**Ataque 3 (algo afrouxa?): nada.** O diff só adiciona: nenhuma linha removida em `bin/`, nos testes, em `tests/config.json` (invariantes) ou em workflow; as asserções existentes ficam. Os mutantes de `tests/mutantes/v049-fechar-diz-pronto.json` (a troca que neutraliza a linha e a que a tira do ramo do rascunho) morreram, aplicados numa cópia descartável e rodando os testes declarados de cada um: FAILED nos dois; sem troca, `python3 -m unittest tests.test_fechar_rascunho` dá 4 testes OK. O `forge-mutante` não rodou (máquina acima do teto de carga); por isso a aplicação à mão.

**Informativa (sem cartão):** a linha anuncia o pronto antes do `gh pr ready`; se ele falhar e a releitura (`reler_apos_ready`) parar, a mensagem de parada sai logo depois, então o registro não induz a erro. Leitura, não recomendação.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff, `gh pr view`/`gh pr checks` (só leitura), shellcheck, os testes do delta e os mutantes em cópia descartável. Lacuna: o varredor de segredos não está no PATH desta estação; o delta não traz segredo, dependência nem workflow.
