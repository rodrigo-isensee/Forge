---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-versao-escritor-unico
commit: f16b22c6033d8eff6016b93f355f5984300175ce
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-21
---
# Review de segurança: v049, PR 1646 (FORGE-VERSAO-NOVA-NAO-TRAVA-SESSAO, PR-1c1), revalidação

Etapa E1.3250, volta 1 (E1.3241/E1.3252). A rodada anterior (reprovado em c36abd19e, commit 0e1abd2fc) fica no git. Delta lido por `forge-check parecer delta`: c36abd19e..f16b22c60, só `bin/forge-changelog` no domínio (`tem_marca` `:53`, `anexar` `:346`, `marcas_por_secao` `:422-431`, `conferir_marcas_novas` `:434-446`, chamada `:461`). Também lidos: `tests/test_changelog_guarda.py` (25 casos, verdes localmente) e as specs novas de `tests/mutantes/`.

## Gatilhos
Gatilhos: controle da fábrica (escritor único da marca de release), analisador de entrada (fragmento e CHANGELOG.md), CI do PR (`conferir`).

## Achados
- A3 (recomendado) bin/forge-changelog:443 · PR que sobe a versão à mão, toca bin/ e escreve a seção nova com a linha exata passa no conferir (rc 0): o PR de release aceita a marca sem medir o diff desde a tag anterior. Correção: nesse ramo, exigir conferir_sem_guarda da versão do PR.

## Sondas

## Detalhe dos achados
Estado dos achados anteriores:
- **A1: corrigido.** S1 (`/tmp/claude-0/s/539871662874/scratchpad/seg-1646/s1.sh`) agora dá rc 1, "linha com 'Guarda:' recusada ... em '## [0.2.0] ...'" (`:443-446`). Teste: `test_s1_linha_sob_versao_fechada_em_pr_comum_reprova`.
- **A2: corrigido.** S2 (`.../seg-1646/s2.sh`): `release --anexar 0.1.1` dá rc 1, "toca caminho de guarda (bin/x). Nada foi gravado.", e o CHANGELOG.md fica intacto (`:346`). Teste: `test_s2_fragmento_de_pr_que_toca_bin_recusado`.

Procura de desvio novo (sondas em `.../seg-1646/s3.sh <caso>`, repositório descartável, sem rede). Recusados com rc 1: a marca posta sob a versão fechada num PR de release legítimo, a marca movida de uma seção marcada para outra, o cabeçalho duplicado com a marca, a marca com CR no fim, com separador de linha U+2028 e com tabulação antes dos dois-pontos. O Counter por (cabeçalho, linha, posição) também pega duplicata da mesma seção. Corpus legítimo: `release --sem-guarda` com diff só em docs e release sem a flag com diff em bin, rc 0 os dois. Passam com rc 0, sem caminho de ataque: a marca no próprio cabeçalho (`## [0.2.0] ... Guarda: não`) e o homóglifo cirílico em "Guarda". Nenhum dos dois é a linha exata na 1ª posição, que é o único casamento previsto pelo V1.1a para o leitor (PR-1c2).

**A3** (média; esforço P; dono `forge:tech-lead`). Evidência: `bin/forge-changelog:443`, `conferir` reconhece PR de release só por `atual != anterior` (`:461`). Caminho de ataque: um autor de PR para a `develop` (Q4) sobe a versão no `plugin.json`, muda `bin/` e escreve à mão `## [X.Y.Z]` com `Guarda: não` na 1ª linha. Resultado: rc 0, "PR de release (versão mudou)" (caso `bump-manual` de s3.sh). A marca deixa de vir só do `release --sem-guarda`, e a trava D2 da promoção ainda não existe. A revisão do PR é a única barreira que resta, por isso o achado é recomendado e não bloqueante. Era permitido pela correção que propus para A1 e aparece agora na dimensão "origem do PR de release". Correção mínima: quando o ramo de `:443` aceita a marca, chamar `conferir_sem_guarda` da versão do PR (falha fechada sem tag; o job do CI faz checkout com `fetch-depth: 0`). Teste: o caso `bump-manual` dá rc 1, e `test_marca_do_release_sem_guarda_passa` continua verde.

CI do head f16b22c60 (run 50919661318, `headSha` igual ao do PR): checks concluídos e verdes, inclusive instalação, suíte 1-10, mutação das cinco specs e catraca. Pendente só `bateria (espera parecer)`, que espera este parecer.

## Riscos aceitos e ferramentas
Riscos aceitos: nenhum. Ferramentas: sondas em repositório descartável no scratchpad, sem rede. Lacuna: gitleaks e zizmor fora do PATH. O delta não toca workflow nem traz credencial.
