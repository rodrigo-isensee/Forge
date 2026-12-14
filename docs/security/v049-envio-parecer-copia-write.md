---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-envio-parecer-copia-write
commit: bce5d59d3e47369be5436584a56547c74b81bcc0
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-14
---
# Review de segurança: v049-envio-parecer-copia-write (PR 1465, E1.2052)

- ci: bce5d59d3e47369be5436584a56547c74b81bcc0 verde

Escopo (1.ª rodada, tudo listado): `git diff c61cbc5a bce5d59d`, 4 arquivos: item 2 de `skills/briefs-e-conferencia/envio-de-parecer.md:8` (a cópia em `.forge/pareceres/<pedido>/<tipo>.md` nasce pelo Write, nunca por `cp`, em chamada própria), a classe `ReceitaDaCopiaPorWrite` em `tests/test_publicar_sonda_s1.py:33` (2 testes), a spec de mutantes `tests/mutantes/v049-envio-parecer-copia-write.json` e o fragmento `changelog.d/v049-envio-parecer-copia-write.md`. Os commits depois do head (aae03471, f1c39fbf) só somam os pareceres de review e QA. CI do head bce5d59d: todos os check-runs `success` ou `skipped` (suíte 10/10, bateria, catraca, instalação), conferidos pela API de check-runs do commit.

Gatilhos: nenhum item da R-SEGURANCA tocado (sem `hooks/`, `docs/regras/`, `tests/catraca.py`, `tests/config.json`, CI, dependência ou segredo); a mudança é só texto da receita que descreve o controle de autoria M9.1 e o teste que a prende.

Conferência do que a receita afirma contra o código (sem mudança de comportamento): a autoria é gravada só pelo PostToolUse do hook (`hooks/conformidade.py:4640`, `autoria`), que reage a Write/Edit; um `cp` no Bash não gera registro e o `publicar` recusa pela autoria (`bin/forge-check:4826`, M9.1). A receita endurece a instrução (fecha o atalho do `cp`, que já era recusado) e não afrouxa controle nenhum. O texto não traz forma de chave nem ID curto de mutante.

Testes: `python3 -m unittest tests.test_publicar_sonda_s1` na cópia do head: 4 testes, OK. Mutante da spec do PR (o `forge-mutante` recusou pela carga da máquina, load1/nproc 1.00 no teto 0.75): aplicado à mão numa cópia descartável de `tests/`, `bin/` e da receita, a troca `de` → `para` da spec (1 ocorrência) derruba os 2 testes de `ReceitaDaCopiaPorWrite` (FAILED, failures=2); sem a troca, OK. Mutante morto.

## Achados

## Sondas

## Detalhe dos achados
Sem achado. Observação sem caminho de ataque: os testes conferem a substring no item 2, não a ausência de `cp` como receita alternativa em outro item; a receita já manda gravar pelo Write no item 1 e no 2, e o hook recusa no `publicar` qualquer cópia sem registro, então não há ganho para quem fugisse do texto.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura estática, `unittest` da biblioteca padrão, mutação manual em cópia descartável, API de check-runs do GitHub. O `forge-mutante` não rodou (semáforo e carga da máquina); `gitleaks` não usado (o diff não toca configuração nem segredo).
