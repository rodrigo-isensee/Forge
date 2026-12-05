---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-g2-c4-corpo-conferido
commit: 939322fed1448b23e36306102cd163760b911e36
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-04
---
# Review de segurança: v049 (E1.183, PR 1175, corte C4 do G2, volta 1)

Gatilhos: controle de portão no `bin/forge-check` (`publicado_no_pr`, leitura do status de parecer).

Revalidação por delta: `forge-check parecer delta` de 3db593d4..939322fe. No domínio, só `bin/forge-check` (uma linha em `publicado_no_pr`). Os testes e as specs de mutante do delta foram lidos como prova do A1.

## Achados anteriores
- A1 (bloqueante) bin/forge-check:2371 · fechado em 939322fe. Os campos agora são `(ler_frontmatter(texto)[0] or {}) | {"parecer": veredito, "commit": origem}`, a correção mínima 1 do parecer anterior. O (parecer, commit) que decide é o conferido no M8.1, e o texto não sobrepõe mais. As outras chaves do texto (`dominio_mais`, critério) continuam do autor do corpo, como no arquivo, e não dão caminho novo: duplicá-las só troca o que ele já escreve.

## Provas do fechamento
- S1 e S2 viraram os testes `PrPeloStatus.test_sonda_seguranca_s1_commit_sem_espaco_nao_troca_a_origem` e `test_sonda_seguranca_s2_parecer_sem_espaco_nao_aprova_o_failure` (`tests/test_forge_pareceres.py:1235` e `:1228`). Junto com a S1 do review, os 3 passam aqui ("Ran 3 tests ... OK").
- Os mutantes C4-M12 (tira a sobreposição) e C4-M4 (realinhado ao `or`) foram rodados com `--processos 1` e carga de 2,6 a 3,0. Os dois morreram em `bin/forge-check:2371`.
- CI do head 939322fe: run 47290425513 com suíte 10/10, baterias, instalação e teto de pulados verdes. O run de catraca 47290433641 está em `success`, com a conferência verde e a espera do rótulo. O `catraca` vermelho vem do run 47290425531, obsoleto no mesmo head, que registra "há 1 rodada(s) mais nova(s) da catraca neste head; esta não decide".

## Riscos aceitos e ferramentas
Sem risco aceito. A suíte inteira não rodou aqui (ordem do dono): vale o CI do head. As ferramentas de segredos e de workflow da skill não estão no PATH (lacuna). O delta não as pede, porque não tem workflow nem segredo.
