---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-mutante-cobertura-texto
commit: e2d57623d759da2a9f40a19c737e291c71e0790c
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-07
---
# Review: v049 (PR 1307, forge-mutante --cobertura lista por hunk a linha de texto coberta ou sem mutante, E1.903)

Primeira rodada, diff inteiro contra a `develop` (Base-sha 9fa2c149) no head e2d57623: código só em `bin/forge-mutante` (+50/-4, `Informativa`, `sem_controle`, `analisar_texto`, o ramo de `cobertura` e o rc, mais o texto de ajuda), dentro do teto H1, um comportamento só; o resto é teste, duas specs novas, o realinhamento de `tests/mutantes/guarda-sem-mutante-11.json`, `skills/qa-testing/referencia.md` e o fragmento.

- ci: e2d57623d759da2a9f40a19c737e291c71e0790c verde
- `gh pr checks` do PR no head: todos `pass` (suíte 10/10, instalação, verificações longas, catraca e conferência); pendente só `bateria (espera parecer)`, que espera este parecer.

## O que conferi
- Requisito do cartão (lote A2): arquivo que não é Python sai por hunk, `coberta · arq:L · <spec>:<id>` quando a 1.ª ocorrência do `de` (a mesma que `mutar` troca) de um mutante do mesmo arquivo cai numa linha nova que conta, senão `sem mutante · arq:L · <60 caracteres>`; comentário `#`, linha em branco e hunk só de remoção não listam nada; binário (NUL), fora do UTF-8, `\r` solto, acima do teto e arquivo removido seguem `não coberto: <arquivo>`; caminho e linha saem com `?` no lugar de controle (categoria Unicode C, inclui bidi). `.py` e `.md` saem iguais.
- rc: as linhas de texto são `Informativa` (subclasse de `str`); `movidas` só reescreve a linha `apagada` e devolve as demais como vieram, então a marca chega intacta ao teste do rc em `bin/forge-mutante:1041`. Nenhum consumidor fora do `forge-mutante` lê `sem mutante` ou `não coberto` da saída (grep em `bin`, `.githooks`, `hooks`, `scripts`, `.github`).
- Os 7 ataques da seção A2 do lote têm teste cada um em `Cobertura`; rodei os novos contra o `bin/forge-mutante` da base: o do ataque 1 e o do 7 caem antes (rc e linha), o do 6 passa antes, como deve (guarda de regressão).
- Os 3 testes existentes com esperado mudado (`test_arquivo_de_shell_sai_nao_coberto_uma_vez_sem_olhar_a_linha`, `test_isenta_para_arquivo_de_shell_e_velha_e_sai_1`, `test_nao_coberto_aparece_e_teste_doc_e_arquivo_removido_ficam_fora`): mesmas entradas, mesmas asserções de rc (0, 1 e 1), só a linha `não coberto: <arquivo>` virou a linha do hunk, que é o comportamento do cartão. Os 4 casos de shell do primeiro (heredoc, `bash -c`, `$[ ]`) seguem como subtestes, sem caso tirado; nenhum teste removido do módulo. O nome antigo do primeiro ficou (renome barrado pela catraca), com comentário na linha da definição dizendo que o nome é da base.
- Fora do brief original, cobertos pelo tech-lead-510 e conferidos aqui só no alcance: `skills/qa-testing/referencia.md` descreve a saída nova (texto por hunk, fora do rc; binário `não coberto`); a spec `-2` existe pelo teto de 8 mutantes por spec; o realinhamento da spec `guarda-sem-mutante-11.json` troca o `de` dos dois mutantes da guarda `não coberto`/`continue` pelo texto novo (`sem_controle(arquivo)`) e aponta o da troca de rótulo para o teste de binário e removido, que é onde o ramo `não coberto` ainda vive.
- Guardas do diff: uma por linha nas specs `tests/mutantes/v049-mutante-cobertura-shell.json` e `-2.json` (12 linhas: `bin/forge-mutante:789`, `:799`, `:801`, `:805`, `:806`, `:810`, `:812`, `:813`, `:816`, `:1025`, `:1026`, `:1042`), cada uma com teste de comportamento do ramo de falha. `--cobertura --base 9fa2c149` no head: rc 0, todas as linhas mudadas `coberta`.
- Rodei à mão, um por vez, `FORGE_SUITE_PROCS=1`: os 9 testes novos ou mudados de `Cobertura` e o vizinho `test_nao_coberto_aparece_e_teste_doc_e_arquivo_removido_ficam_fora`, todos OK; `bin/forge-mutante` com as duas specs do pedido, `--processos 1`: 12 de 12 morreram, rc 0; a spec `guarda-sem-mutante-11.json`, só os dois mutantes realinhados: os dois morreram (linha 1026).
- Commit: um só, Conventional Commits em português; fragmento em `changelog.d/`, sem tocar o `CHANGELOG.md` nem a versão.

## Achados
- A1 (recomendado) bin/forge-mutante:816 · a linha de texto usa o mesmo prefixo `sem mutante` da condição Python que conta no rc; numa saída mista (rc 1) quem lê não sabe qual linha barrou. Um rótulo próprio (por exemplo `texto sem mutante`) ou um sufixo `· informativa` tira a dúvida; cabe no A3, que mexe no rc do YAML.

## Sondas

## Parecer
Aprovado no head e2d57623. Faz o que a fatia A2 pede, nem mais nem menos; o rc não muda; os 3 testes com esperado novo trocam só a linha esperada pelo comportamento do cartão, sem afrouxar asserção nem esconder caso; mutantes do diff mortos; CI do head verde. O único achado é de leitura da saída e vira cartão depois do merge (ou entra no A3).
