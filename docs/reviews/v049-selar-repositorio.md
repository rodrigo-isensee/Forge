---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-selar-repositorio
commit: fe8b210b9ef58f46bbb2299429776ed8d626e1b0
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-16
---
# Review: v049-selar-repositorio (PR 1558, revalidação E1.2537)

Revalidação (H3) do review de 5cf7020 no head fe8b210, só o delta. Instância distinta do autor.

Delta lido (`forge-check parecer delta docs/reviews/v049-selar-repositorio.md`, intervalo 5cf70202..fe8b210b, domínio código e testes): `bin/forge-check`, `changelog.d/v049-selar-repositorio.md`, `skills/checagem-do-brief/por-tema.md`, `tests/mutantes/v049-selar-repositorio-4.json`, `tests/test_selo_repositorio.py` (commits a7ce221e, a44dd768, fe8b210b).

## Achados
- A1 (recomendado) bin/forge-check:12355 · `copia_fora_do_sha` lê o corpo inteiro: brief de parecer que cite a cópia de uma rodada anterior (`-parecer-<papel>-<sha12 velho>`, comum em revalidação) reprova o selo (S1), a mesma classe do A1 de 5cf7020; ancorar na linha de `linha_da_copia_local` evita.

## Sondas
- S1 · `copia_fora_do_sha` com Revisar-sha `a`*40 e, em `## Ler`, `- volta 1 revisada na cópia /wt/x-parecer-tech-lead-bbbbbbbbbbbb` · espera: sem reprova (citação, não a cópia) · obtido: `base: a cópia do parecer no corpo (...) diverge do Revisar-sha aaaaaaaaaaaa; gere o brief de novo`

## Parecer
Aprovado. Os achados cobrados nesta rodada foram resolvidos:
- A1 anterior (review, `COPIA_NO_CODIGO` lia qualquer `git -C ... worktree add`): o padrão agora exige o texto fixo de `linha_da_copia_local` ("criada no repositório do código com `git -C ..."), o mesmo que `montar_brief` grava. `test_exemplo_de_git_c_fora_da_linha_da_copia_nao_reprova` é exatamente a minha S1 anterior e espera (raiz, `refs/remotes/origin/`, None); o mutante da linha `bin/forge-check:11429` (`tests/mutantes/v049-selar-repositorio-4.json`) volta o padrão antigo e o teste o mata.
- A4 da segurança (cópia do parecer fora do Revisar-sha): `copia_fora_do_sha` roda nos dois caminhos de `corrigir_revisar_sha` (Revisar-sha já igual e regravado) sobre o texto final e reprova, sem regravar, quando o sha de 40 de `worktree add` ou o sufixo `-parecer-<papel>-<sha12>` diverge. Os casos S4 (Revisar-sha editado), S5 (apagado), S6 (só o sha do corpo) e S6 do sufixo cobrem cada ramo, e os quatro mutantes novos de `tests/mutantes/v049-selar-repositorio-4.json` (linhas 12336, 12347 e 12356) tiram um lado por vez (um por linha de guarda). O sufixo com lookahead `(?![0-9a-f])` não aceita prefixo mais longo. O fechamento do A4 é da segurança (`R-SEGURANCA`).
- O A1 acima é recomendado: a falha é fechada (reprova, não aceita), com saída clara, e o brief que o `brief gerar` monta não cita cópia antiga; o custo é um falso positivo em brief editado à mão.

Documentação (`por-tema.md`) e changelog batem com o código. Delta de cerca de 15 linhas de código em `bin/forge-check`, um comportamento, dentro do H1; commits em Conventional Commits. Rodado aqui, ambiente limpo: `python3 -m unittest tests.test_selo_repositorio`, 28 casos, OK. A mutação local não roda no sandbox (semáforo); a prova é o CI do head.

- ci: fe8b210b9ef58f46bbb2299429776ed8d626e1b0 verde
Run `CI` 49777039194 no head: suíte 10/10, as 4 specs de mutação do diff (`-4.json` com os cinco mutantes novos), instalação, verificações longas e `bateria (pareceres)`; `catraca (conferência)` do run 49777725515 verde.
