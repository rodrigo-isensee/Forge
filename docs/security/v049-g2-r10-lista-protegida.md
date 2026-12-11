---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-g2-r10-lista-protegida
commit: 4d097b4bfc7f19c569895646fba372c7925cda73
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-11
---
# Review de segurança: v049, PR 1403 (G2 R10, lista fechada em PROTEGIDOS)

E1.1551, contra os ataques A1 a A5 e D1 a D6 da E1.1542, no head 4d097b4b (base develop 34899e71).

Gatilhos: controle do Forge (catraca, PROTEGIDOS), governança de contribuição (R-CONFORMIDADE, ADR 0008).

- ci: 4d097b4bfc7f19c569895646fba372c7925cda73 vermelho (run 48768325611: `suíte (python 3.12, parte 6/10)` falha, 1 FAIL em `tests/test_fechar.py:831`; `bateria` vermelha por agregar a parte 6; `catraca` e `catraca (conferência)` verdes, run 48768724672, depois da descrição completada)

## Achados
- A1 (bloqueante) bin/forge-fechar:2472 · Defeito provado no CI do head: o caminho da lista entrou em PROTEGIDOS e o literal dele no forge-fechar viola test_fechar (tests/test_fechar.py:831, "lista de controles vem da catraca e não é copiada no script"); a suíte parte 6/10 fica vermelha e o merge para.

## Sondas
- S9 · python3 -m unittest test_fechar.Fechar.test_lista_de_controles_vem_da_catraca_e_nao_e_copiada_no_script (CI run 48768325611, job 149925837470) · espera: ok · obtido: FAIL, '.github/pareceres-lista-fechada.json' unexpectedly found em bin/forge-fechar

## Ataques da E1.1542 no head (catraca do head, sem monkeypatch)
Sondas em repositório temporário (clone `--shared` do head), `regra_protegidos` e `main` de `tests/catraca.py` do head:
- S1 (A1, criar `[]`): 1 violação `mudança em .github/pareceres-lista-fechada.json`; pela CLI `--modo regras` com eventos vazios, rc=1 (na base: rc=0, vazio). Fechado.
- S2 (A2, `[]`→`[1]`): 1 violação; só espaço (`[1]`→`[ 1 ]`): 1 violação, `acrescimo_inerte` False. Fechado.
- A4 (`{}`, `"x"`, `[1.5]`, `[true]`): 1 violação cada. Fechado.
- S3 (`git mv` para `.github/outra.json`) e S4 (`git rm`): 1 violação cada, no caminho antigo. Fechado.
- S5 (A5, pasta `<lista>/x`): 1 violação `mudança em .github/pareceres-lista-fechada.json/x`, por prefixo (`tests/catraca.py:1235`, `startswith`). S6 (link simbólico no caminho): violação do caminho. Fechado.
- S8 (D1): `regra_protegidos` da base sobre base..head real dá `[]` e `acrescimo_inerte(tests/catraca.py)` dá True: o corte aperta e passa sem rótulo, como deve.
- D1: o diff do PR toca só `tests/catraca.py` (1 linha, `:51`), `tests/test_catraca.py` e `changelog.d/v049-g2-r10-lista-protegida.md`; não cria a lista. Conferido.
- D2: dos 11 PRs abertos para a develop, nenhum toca o caminho (`gh pr list --json files`, hoje); a lista não existe em `origin/develop`. A conferência repete-se no merge (tech-lead).
- D3: segue aberto como cartão; é a causa do A1 (três literais: `bin/forge_pareceres.py:23`, `hooks/conformidade.py:193`, `bin/forge-fechar:2472`).
- D4 (carona no rótulo): fora do R10, segue para o R11 (E1.1547).
- D5: dia a dia (`hooks/conformidade.py`) + lista: a violação da lista fica depois de `sem_os_dispensados`. Coberto também pelo T10 do PR.
- D6: informativa, local; sem mudança.
- Testes T1 a T11 da E1.1542 presentes em `tests/test_catraca.py` (classes do diff, `test_criar_a_lista...` a `test_t11_main_sem_rotulo...`).

## Detalhe dos achados
A1. Evidência: `bin/forge-fechar:2472` (literal do caminho), `tests/catraca.py:51` (entrada nova), `tests/test_fechar.py:828-831` (todo item de PROTEGIDOS, exceto `tests/catraca.py`, não pode aparecer no script). O PR fecha os ataques do R10, mas o head não é mesclável: a parte 6/10 da suíte, obrigatória, falha por causa da própria mudança. Severidade: média (bloqueia o merge, não abre caminho de ataque). Correção mínima (D3): o `bin/forge-fechar` deixa de copiar o caminho e o pergunta ao leitor único (ex.: lê `LISTA_FECHADA` de `bin/forge_pareceres.py` ou um subcomando do `forge-check`), mantendo o critério `cat-file -e` só se for o mesmo dos outros leitores; o T8 do PR passa a prender os leitores restantes. Não se afrouxa `tests/test_fechar.py:829` com uma exceção nova para a lista (seria copiar o controle no script, o que o teste proíbe). Esforço: P. Dono: o autor do PR 1403.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Suíte inteira não rodada (lida no CI); rodados à mão o teste que falhou no CI (local: FAILED, 1 falha, igual ao CI) e as duas classes novas de `tests/test_catraca.py` (`ListaFechadaDosPareceresEProtegida`, `ListaFechadaAtaquesDaSeguranca`: 12 testes, OK). Sem ferramenta externa.
