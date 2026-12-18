---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-decisao-a-mao-recusada
commit: e761c13a9797d389c2830d344f3279a8bed29968
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-17
---
# Review: v049 (E1.2695, PR 1579, revalidação da volta 1)

## Achados
- A1 (recomendado) hooks/conformidade.py:1866 · Na queda pelo literal, as strings descontam a decisão do `old_string` que não casa: 1.ª edição põe a decisão, 2.ª a traz com linha inexistente, rc=0 (era 2; S1). Sem efeito: o MultiEdit falha inteiro. Sugestão: não descontar o `old_string` ausente.

## Sondas
- S1 · MultiEdit em P2: 1.ª edição HIST → HIST+NOVA, 2.ª `old_string` NOVA+"\nlinha que nao existe" → "y", nas duas sessões · espera: 2 · obtido: 0 no e761c13a (2 no 9fae4178)
- S2 · MultiEdit em P2: 1.ª edição HIST → HIST+"x\n", 2.ª `old_string` "nao existe" → NOVA, nas duas sessões · espera: 2 · obtido: 2 (a sonda (c) do A1 anterior, antes rc=0)

## Parecer
Aprovado no head `e761c13a`, revalidação da volta 1. afrouxamento real: não.

**Delta lido** (`forge-check parecer delta docs/reviews/v049-decisao-a-mao-recusada.md`, intervalo `9fae4178..e761c13a`, no domínio: `hooks/conformidade.py`, `tests/mutantes/v049-decisao-a-mao-recusada-4.json`, `tests/test_decisao_a_mao_recusada.py`). Nada fora dele foi relido.

**Review A1 (old_string ausente cai nas strings): coberto.** `edicoes_em_ordem` ganha `literal` (guarda em `hooks/conformidade.py:1835`), ligado só no `acrescenta_decisao`; o `remove_linha_protegida` segue pela troca, sem o literal, como era. A conferência é sobre o texto intermediário, então a 2.ª edição do MultiEdit é vista depois da 1.ª, como na ferramenta. As três sondas do parecer anterior agora recusam: (b) é o caso `m1d-edit-velho-ausente-bloqueia`, (a) cai no mesmo caminho e (c) é a S2. O caso `m1d-edit-velho-ausente-sem-decisao-libera` prova que a remoção não pede o literal. O A1 deste parecer é o resto do mesmo tema, sem gatilho (a ferramenta recusa o MultiEdit com `old_string` que não acha, o mesmo motivo do parecer anterior): fica como recomendado, para cartão.

**QA A1 (link duro sem linha protegida segue livre) e QA A2 (pedido pelo til):** testes novos `test_link_duro_para_o_pedido_bloqueia` (trecho `src/dup.js`) e `test_pedido_pelo_til_na_pasta_de_controle_bloqueia`; a linha do `expanduser` (2644) já existia, só faltava o teste. O mérito do teste é do QA; daqui, só que os mutantes DM-M24 e DM-M25 apontam para eles.

**Segurança S9 (recusa do M1 com trava=TRAVA):** a recusa da linha de portão à mão ganha `trava=TRAVA, alvo=caminho`, igual à irmã da remoção logo abaixo; `test_linha_de_portao_a_mao_na_pasta_de_controle_bloqueia` exige código 2 na sessão do Forge. Só deixa mais estrito.

**Mutantes DM-M24 a DM-M28** (`tests/mutantes/v049-decisao-a-mao-recusada-4.json`): um por guarda do delta (DM-M26 na trava, DM-M27 e DM-M28 nos dois operandos da guarda literal) mais os dois de teste do QA. `forge-mutante --cobertura --base 9fae4178`: `coberta · hooks/conformidade.py:1835 · DM-M27, DM-M28`. A morte vem do job `mutação (specs do diff) (tests/mutantes/v049-decisao-a-mao-recusada-4.json)`, verde no head; a rodada local não rodou (semáforo: carga acima do teto), sem refazer o CI.

**Afrouxamento real: não.** O literal só troca o veredito do Edit cujo `old_string` não está no arquivo, que a ferramenta não aplica; nos casos aplicáveis o veredito é o mesmo. Nenhum item de `invariantes` muda. Rodado nesta revisão: `python3 -m unittest tests.test_decisao_a_mao_recusada`, 11 testes OK no head.

**CI.** `gh pr checks 1579` no `e761c13a`: suíte 10/10, teto de pulados, bateria (passos, verificações longas, python 3.14), instalação, mutação (lista e as 6 specs do diff), árvore provada e `catraca (conferência)` verdes; pendentes só `bateria (espera parecer)` e `catraca (espera rótulo)`.

- ci: e761c13a9797d389c2830d344f3279a8bed29968 verde
