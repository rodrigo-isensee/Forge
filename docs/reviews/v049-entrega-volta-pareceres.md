---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-entrega-volta-pareceres
commit: 2f87f656d072078c75c24f5010230246335ed299
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-14
---
# Review: v049 (E1.2143 e E1.2174, PR 1486, conserto da E1.2137), revalidação da volta 1

- ci: 2f87f656d072078c75c24f5010230246335ed299 verde

## Achados
- A1 (recomendado) bin/forge-check:3732 · a condição do papel autor da volta (E50.6: sem trazido e autores vazio ou com o papel do portão) se repete em 4 pontos; um predicado único evita que uma cópia divirja das outras (cartão nas ideias; da 1.ª rodada).
- A2 (recomendado) bin/forge-check:3740 · nenhum teste isola o contexto do selo: registro com X e sha256 certos, publicado em outro contexto, não tem caso; um mutante que tirasse o contexto da tupla sobreviveria (cartão nas ideias; da 1.ª rodada).
- A3 (recomendado) bin/forge-check:3751 · `superado_na_pasta` só vê rodadas commitadas na pasta; um reprovado de X3 já no registro do `parecer publicar` e ainda não commitado não supera o aprovado de X2. Ler também o registro (mesmo contexto, commit descendente de X) fecha a janela (cartão; mérito da segurança).

## Revalidação por delta (83b96c60..2f87f656, volta 1: A1 e A2 da segurança)
Delta lido (`forge-check parecer delta`: `bin/forge-check` mudou depois do parecer): `bin/forge-check` (+33 -6), `changelog.d/v049-entrega-volta-pareceres.md`, `tests/mutantes/v049-entrega-volta-pareceres-2.json`, `-3.json`, `-4.json` e `tests/test_forge_check_entrega.py`.

- Segurança A1 (S1, cópia do aprovado superado para outro arquivo): `superado_na_pasta` (`bin/forge-check:3751`) recusa o X quando outra versão da pasta do tipo, com a mesma `branch:`, cita um `commit:` sha40 de que X é ancestral próprio; lê as versões do Base-sha e de `Base-sha..head` (`rev-list --full-history`, como o `veredito_trocado`), filtra por `git grep -F` da branch e falha fechada em rev-list, grep (>1) e merge-base (código diferente de 1). Chamada depois do selo (`bin/forge-check:3746`), sem afrouxar o caminho anterior.
- Segurança A2 (S2, CR antes do `---`): o frontmatter e o selo leem o mesmo texto normalizado (`bin/forge-check:3729`), e o frontmatter do bruto diferente do normalizado não ancora (`bin/forge-check:3732`). Falha fechada: o CRLF legítimo ancora (teste próprio).
- Testes: `python3 -m unittest tests.test_forge_check_entrega.VoltaComPortaoRetomado`, 27 OK (eram 18), com S1, S2, CRLF, outra branch, commit curto, commit desconhecido e git que falha.
- Guardas: `forge-mutante --cobertura --base 83b96c60` cobre cada linha de guarda do delta; `--conferir --base 83b96c60`: trechos no lugar; a rodada das specs -2, -3 e -4 só no diff, 1 processo, deu 19 de 19 mortos, rc=0 (o mutante da versão sem frontmatter em `bin/forge-check:3765` morre por erro de leitura, aceitável: o teste declarado falha sob ele).
- Tamanho (H1): o item soma cerca de 57 linhas de código, um comportamento, dentro do teto. Nome próprio da pasta (`da_pasta`) mantém únicos os trechos dos mutantes antigos, sem tocar no código deles.
- Changelog: o fragmento descreve as duas recusas novas.
- O mérito das recusas como mitigação é do parecer do `security-engineer` (`R-SEGURANCA`), que este review não refaz; o A3 fica para ele pesar.
- CI do 2f87f656 verde em `gh pr checks 1486` (run 49361847594: suíte 1 a 10, instalação, bateria de passos, pareceres e verificações longas, teto de pulados; run 49361873181: catraca da conferência), fora `bateria (espera parecer)`, `catraca (espera rótulo)` e `catraca`, que esperam o parecer ou o rótulo.

## Parecer
Aprovado no head 2f87f656 (portão independente; o autor é outra instância do tech-lead). As duas correções da volta respondem ao A1 e ao A2 da segurança com teste do ramo de falha e mutante por guarda; os achados acima são recomendados e viram cartão depois do merge.

1.ª rodada (084a6346): `parecer_publicado_na_volta` ancora, nas etapas de código, o parecer cujo `commit:` é trabalho da branch e cujo texto do head está no registro do `parecer publicar` com o contexto do tipo, ligado por `or` ao `parecer_ancorado`; falha antes e passa depois nos casos dos PRs 1473, 1480 e 1462.
