---
tipo: revisao-devops
contrato: 1
pedido: release-0.50.6
branch: melhoria/release-0.50.6
commit: 888ca01e1a2a4c4a60f099b2f1baaba6c12cb66a
parecer: aprovado
revisor: forge:devops-engineer
data: 2026-12-23
---
# Review de devops: a leva da 0.50.6 contra a main (PR 1697, E1.3603)

## Achados

- A1 (recomendado) templates/projeto/.claude/settings.json:38 · projeto novo segue sem .forge/run/versao-nova e .forge/run/abertura no denyWrite; falta o dono aplicar docs/engineering/v049-trecho-deny-write.patch. A 0.50.5 prometia o ajuste para a 0.50.6; está declarado no corpo do PR.
- A2 (recomendado) .github/workflows/release.yml:104 · os pulados das partes duram 1 dia: passado o prazo, "Re-run failed jobs" que só refaça o teto reprova por falta de artefato (falha fechada). Usar então "Re-run all jobs".
- A3 (recomendado) .github/workflows/ci.yml:217 · no push na main do 7fd066e49 (run 51364193016) a cobertura informativa bateu os 45 min e o run do CI ficou cancelado; o ci.yml não muda na leva e deve se repetir na 0.50.6. Não trava a publicação.
- A4 (recomendado) .github/workflows/release.yml:197 · o ruleset tags-v-imutaveis cobre só refs/tags/v*; a ref sem-guarda/* pode ser movida ou apagada por quem tem escrita. Propor ao dono estender o ruleset antes de algum leitor usar a marca.
- A5 (recomendado) scripts/preparar-estacao.sh:124 · actionlint e zizmor não estão nesta estação; rodaram verdes no CI do head revisado. Rodar o preparo da estação.

## Detalhes
**Aprovado.** Nada impede a promoção pelo lado de pipeline, release e volta.

- ci: 888ca01e1a2a4c4a60f099b2f1baaba6c12cb66a verde

Lido por `gh pr checks 1698` no commit: passaram as suítes 3.12 (partes 1 a 10), o teto de pulados, a instalação, a mutação, a catraca e o job `bateria (passos)`, onde rodam `actionlint` e `zizmor`; os jobs do push na develop e a cobertura foram pulados. Só `bateria (pareceres)` e `bateria` estão vermelhos, à espera dos pareceres.

### Perguntas da etapa
1. **A publicação sai sozinha depois do merge na main?** Sim, pela leitura. O `release.yml` dispara no push na main; não há tag `v0.50.6`, então o job `release` cria a tag e a release com a seção 0.50.6 do `CHANGELOG.md`. A primeira linha das notas é "### Adicionado", então a marca "sem guarda" não é criada, como deve numa leva que toca caminho de guarda. Limite: o `release.yml` novo nunca rodou no GitHub; a primeira execução é a da própria 0.50.6.
2. **As duas versões do plugin batem com o `CHANGELOG`?** Sim. `.claude-plugin/plugin.json` e `dev/.claude-plugin/plugin.json` em 0.50.6, seção `[0.50.6]` de 23/12 com 20 entradas, uma por fragmento apagado pela marca (duas reescritas depois, na E1.3630); `changelog.d/` só com o README. `scripts/conferir-release.py --base origin/main` passou (0.50.5 para 0.50.6).
3. **O corpo diz que não há volta para a 0.50.5 sem a tag?** Sim, em "Para quem atualiza". Conferido em `bin/forge_versoes.py`: sem a tag, `fixar_plugin` recusa antes de mexer no plugin. Não ensaiado.

### A leitura antecipada (`docs/kanban/leva-0506-devops.md`)
Ela foi feita em `ae2c6acb8`; a marca acima dele só muda as duas versões, o `CHANGELOG.md` e os fragmentos. Conferido e confirmado:
- O único workflow do diff contra a main é o `release.yml`; `ci.yml`, hooks, `docs/regras/`, `templates/`, `tests/config.json` e `tests/catraca.py` iguais; nenhum `Dockerfile`, compose ou IaC.
- Run 51364193020: as duas tentativas canceladas no job `testes` depois de 25 min, `release` pulado. A última publicada é a v0.50.4.
- Grafo novo: `arvore`, `partes` (10 pernas, 15 min cada), `pulados`, `testes` (`always()`, sem permissão), `release`. `testes` falha fechado, só o `release` tem `contents: write` e o passo da tag não mudou. Ações fixadas por SHA; o token só nos passos da árvore e da publicação.
- Tempo: as 10 pernas do commit revisado levaram de 277 a 400 s, contra o teto de 900 s.
- A simulação de merge de `origin/main` (7fd066e49) e de `origin/homolog` com o commit revisado não tem conflito, e a árvore resultante é a dele.
- Ressalva ao texto dela: o corpo do PR já diz "cancelado nas duas tentativas", e o #1689 segue aberto, fora desta leva.

Os testes dos workflows que o diff toca (`FiacaoDoCI`, `CI`, `LeituraDosWorkflowsTest`): 42, todos passaram à mão. A suíte inteira não rodou aqui (vale o CI).

### Regras afrouxadas na versão
`tests/catraca.py --modo regras --base origin/main` acusa três itens (os dois arquivos protegidos e o teste do mutante) e pede a conferência de sete testes com valor esperado trocado, o mesmo que o corpo declara.

| PR | Arquivo | O que muda na regra | Afrouxa? |
|---|---|---|---|
| 1675 | `bin/forge-check` | o arquivo de etapas fechadas é dividido em partes; falha ao gravar não tira nada do pedido; nenhum portão muda | não |
| 1679 | `bin/forge-copia` e o teste dele | o `deps --selar` passa a apagar a espera recusada pelo conteúdo, a repetida e a vencida; as recusas seguem | não; muda o que se apaga |
| 1684 | `.github/workflows/release.yml` | a suíte da release roda em 10 partes com o teto; a publicação segue presa aos testes | não |
| 1692 | `tests/test_forge_mutante_teto.py` | a mensagem nomeia o cgroup; a asserção nova proíbe mais (`CPU` ou `load1`) | não |

Os sete testes: os três da migração 0.50.5 passam a exigir saída 1 onde antes aceitavam aviso com saída 0 (mais rígido); os três do `release.yml` acompanham o grafo novo e mantêm escrita só no `release`, partes só sem prova e token só onde precisa; o do mutante está na tabela. Fora dela, `CAMINHOS_DE_GUARDA` (1694) cresce, o que fecha o achado da 0.50.5 sobre `migrations/` e `scripts/`; o `--limpar` (1682) e a migração (1683) recusam mais; o 1687 tira `GITHUB_BASE_REF` só dos processos de teste.

afrouxamento real: não

O PR para a `main` precisa do rótulo `afrouxa-regra` do dono pelos três itens da catraca, aplicado depois do último push.

### A 0.50.5 sem tag nem release
Não se publica sozinha: o merge da 0.50.6 cria só a `v0.50.6`, e o conteúdo dela chega dentro da nova. Não repetir o run 51364193020, que usa o workflow antigo. Publicar ou não a `v0.50.5` é decisão do dono, já declarada no corpo do PR.

## Custo e rollback
Repositório público com runner padrão `ubuntu-26.04`: sem custo em dinheiro nem recurso novo. Com a árvore provada na develop, a release é curta; sem prova, as 10 partes somam cerca de 50 min de runner e uns 10 min de relógio.

Se a publicação falhar depois do merge: ler o log antes de repetir (`R-CUSTO`); falha de infraestrutura, "Re-run failed jobs" (A2); teste vermelho ou defeito no workflow, consertar pelo fluxo com versão nova. Nunca criar tag ou release à mão. Enquanto a release não sai, quem usa o Forge segue na última tag publicada.

Volta depois de publicada: versão nova que reverte, pelo mesmo fluxo; no projeto, a volta para a v0.50.4 tem tag, a para a 0.50.5 não. A migração 0.50.5 só acrescenta entradas ao `denyWrite`, sem dado a desfazer.

## Revalidação
E1.3616: parecer regravado sob `pedido: release-0.50.6`, que a promoção exige, e publicado no PR 1698. Conferido no git: de `52ec878db` (a marca) ao head `cb8538869` o delta são só os quatro pareceres em `docs/{devops,qa,reviews,security}/release-0.50.6.md`. `origin/main` segue em `7fd066e49`, sem tag `v0.50.6`, e a simulação de merge de `main` e `homolog` com a marca dá a árvore dela. Veredito, achados e tabelas sem mudança.

E1.3633: parecer passa a valer sobre `888ca01e1`, que só muda duas entradas do `CHANGELOG.md`. Conferido no git: da marca `52ec878d` até ele só mudaram os quatro pareceres e o `CHANGELOG.md`. As duas frases batem com o código:
- E1.3494: `ESPERA_AUTOMATICA = False` em `bin/forge-copia`, como no `7fd066e49` (a 0.50.5).
- E1.3465: as duas entradas são as de `migrations/0.50.5/migrar`; o `forge-upgrade` só roda passo de versão acima da gravada, não há `migrations/0.50.6`, e nem o `forge-upgrade` nem os hooks avisam quem ficou sem elas.

Notas: o `awk` do `release.yml`, rodado à mão neste commit, extrai a seção 0.50.6 inteira e só ela (20 entradas; "Adicionado", "Alterado" e "Corrigido"), com "### Adicionado" na primeira linha. `conferir-release.py --base origin/main` passou. `origin/main` segue em `7fd066e49`, sem tag `v0.50.6`, e a simulação de merge de `main` e `homolog` dá a árvore do commit. Veredito e achados sem mudança.
