---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-erros-linha-narrativa
commit: d986de19e97ac5307692d98aaffc878c98556d48
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-07
---
# Review de segurança: v049 (E1.861, PR 1300)

Gatilhos: controle do Forge (`bin/forge_erros.py`, contagem de erros do time que a retro de erros precisa classificar antes do fechamento)

## O que li
- `bin/forge_erros.py:68`: a guarda troca `MARCA_DE_ERRO.search(linha)` por `MARCA_DE_ERRO.match(linha, d.end())`. Com isso, só conta a marca que vem logo depois da hora.
- `tests/test_forge_erros.py`, os 2 testes novos; `tests/mutantes/v049-erros-linha-narrativa.json`; a guarda da marca em `tests/mutantes/v048-forge-erros.json` (o `de` acompanha a linha nova); o fragmento do changelog.
- Varri todos os `## Histórico` de `/root/.forge-contrib/docs/pedidos/*.md` com a guarda da base e a do head: 241 linhas deixam de contar. Pelo padrão, 192 delas são `ERRO-JARVIS` anotado depois de uma frase de narração (`. ERRO-JARVIS: ...`, `(ERRO-JARVIS: ...)`, `; ERRO-JARVIS: ...`). Essas linhas registram erro de verdade, não citam a marca.

## Achados
- A1 (bloqueante) bin/forge_erros.py:68 · Erro real do Jarvis anotado depois da narração deixa de contar: v049.md:2042 (`... não R-TETO. ERRO-JARVIS: os briefs E1.626 a E1.628 ...`), que a retro 0.49.1 classifica como `base`, some (S1). O brief exige que nenhum erro real deixe de contar.

## Sondas
- S1 · erros_dos_pedidos('/root/.forge-contrib'), chaves v049@ da base 399f3d81 e do head d986de19 · espera: v049@2026-12-05 19:50#0970d823 nas duas · obtido: base 12 chaves com ela; head 7 chaves sem ela

## Detalhe dos achados
**A1.** Evidência: `bin/forge_erros.py:68`. No pedido v049 a linha da hora 2026-12-05 19:50 (`docs/pedidos/v049.md:2042` na pasta de controle) é erro real. A retro `docs/retrospectivas/erros-0.49.1.md:14` a classifica como `base`/`jarvis`. Das 5 chaves que saem da contagem do v049 (de 12 para 7), 4 só citam a marca (23:38, 10:57, 11:26, 14:00) e uma é esse erro. O hábito continua: a linha é de 05/12, e há 192 anotações nesse formato em v046 a v049, v0481, versao-03x e versao-04x.
- Caminho de ataque: quem escreve o Histórico (o Jarvis) põe o `ERRO-JARVIS:` depois de uma frase de narração. O `falta_na_retro` não cobra a classificação, e o fechamento passa com o erro fora da retro. É um repúdio sobre o controle de erros: o erro do time some da contagem. O cartão ERROS-HISTORICO-LIDO-COMO-ERRO pede o contrário: "erro do Jarvis em texto livre contado" (`docs/kanban/triagem-ideias-0512-tarde.md:55`). Não é necessário agir de má-fé: o formato já é o mais comum.
- Severidade: média. É controle interno de governança, sem atacante externo, mas o PR é justamente um controle com gatilho.
- Correção mínima, provada no corpus: a marca conta quando abre o texto ou abre uma frase (depois de `. `, `; ` ou `(`), fora de crase e sem `-` ou letra logo depois. Exemplo: `(?:^|[.;(] )(?:ERRO-[A-Z]+|ERRO DE |ESCAPE|CONGELAMENTO)(?![-\w])`, aplicada ao texto depois da hora sem os trechos entre crases. No v049 essa forma dá 8 chaves: as 7 do head mais a das 19:50. As 4 citações continuam fora, e os 3 casos de `test_marca_no_meio_da_frase_nao_conta` também. Somar um teste com a forma de `v049.md:2042` e um mutante que o mate.
- Esforço: P. Dono: tech-lead (autor da E1.845).
- Sobre o A1 do review (hora repetida antes da marca, `- <data hora>: 11:0x: ERRO-JARVIS:`): a forma acima não cobre esse caso; avaliar junto, se o autor quiser.

## Verificações
- `python3 -m unittest` dos 2 testes novos e de `test_fora_do_historico_sem_marca_sem_data_ou_modelo_nao_contam` (o da guarda da marca): 3 testes, OK. A suíte inteira e a mutação grande ficam no CI.
- ci: `gh pr checks 1300` no head remoto fd5c7cce (d986de19 mais o parecer de review): bateria (passos), instalação e catraca (conferência) ainda pendentes. Isso não muda o veredito, que é reprovado pelo A1.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Usei só leitura local e a sonda S1 na biblioteca padrão. Não rodei varredura de segredos: o diff não traz credencial nem configuração.
