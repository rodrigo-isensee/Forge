---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-rotulo-lista-da-main
commit: fbb3cb8fa8dc2a0882bf4ad57a5a099ce3528e69
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-02
---
# Review de segurança: v048 (E14.1270, PR 1123, 1ª rodada)

- ci: fbb3cb8fa8dc2a0882bf4ad57a5a099ce3528e69 verde

`gh pr checks 1123` no head fbb3cb8f (runs 46805038053 e 46805038062, os dois com headSha fbb3cb8f e conclusão success): suíte 3.12 partes 1 a 10, passos, verificações longas, python 3.14, instalação, teto de pulados, árvore já provada, pareceres e `catraca (conferência)` em pass; o check exato `catraca` fica em espera ("catraca (espera rótulo)") e `bateria` espera os pareceres. Não há descendente só de pareceres no remoto, por isso a linha sem `via`.

Diff lido: `git diff 7bdba426..fbb3cb8f` (11 arquivos), com foco em `tests/catraca.py` (lista da main, `LIMITE_DA_LEVA`) e `bin/forge-fechar` (`item_da_lista`, `itens_com_rotulo`); workflow `catraca.yml` relido para a fonte da API e os gatilhos de evento.

Gatilhos: controle do Forge (catraca do PR da main, ADR 0018 Emenda ROTULO-PELO-TIME R3), regra de conformidade R-CONTRIB, guarda de CI.

## Achados
- A1 (bloqueante) tests/catraca.py:1924 · ITEM_DA_LISTA casa a linha crua do corpo: dentro de `<!-- -->`, ou depois de `<!--` sem fecho, a linha conta para a catraca e some na tela do dono (S1, S3). Tirar os comentários antes, como em 1848 e 2128, e o `<!--` sem fecho até o fim do corpo.
- A2 (bloqueante) tests/catraca.py:1921 · os candidatos são só os #n dos assuntos: PR rotulado mesclado na develop com assunto sem #n (merge com --subject, squash editado) nunca é lido e a lista passa sem ele (S2). Somar os PRs com o rótulo pela API, com teto e falha fechada, cruzando merge_commit_sha com o intervalo.
- A3 (recomendado) tests/catraca.py:1905 · o rótulo é lido no estado atual: tirado do PR depois do merge na develop, o item deixa de ser exigido na lista. Valer o rótulo presente no merge (eventos labeled/unlabeled até merged_at, como já faz a lista dos rotulados).
- A4 (recomendado) bin/forge-fechar:1810 · o motivo sai do título sem filtro: `[afrouxa-regra: x <!--]` gera `- #n · motivo: x <!-- · pedido: p`, que esconde as linhas seguintes no corpo renderizado (S3). Com `<`, `>` ou crase no motivo, cair na linha de preenchimento à mão.

## Sondas
- S1 · test_catraca.ListaDaMain com #10 e #12 rotulados, corpo = self.corpo(10) + "<!--\n- #12 · motivo: ordem do dono · pedido: v048\n-->\n" · espera: rc 1 (#12 falta na lista visível) · obtido: rc 0
- S2 · test_catraca.ListaDaMain com #10 citado e #13 rotulado, merge_commit_sha no intervalo e assunto "Merge branch x into develop", corpo = self.corpo(10) · espera: rc 1 (#13 falta) · obtido: rc 0
- S3 · item_da_lista 77 'fix(x): y [afrouxa-regra: ADR 3 <!--] (v048 E1.2)' e corpo com essa linha e a de #78, os dois rotulados · espera: rc 1 ou linha recusada · obtido: linha "- #77 · motivo: ADR 3 <!-- · pedido: v048" e rc 0

## Detalhe dos achados
**A1.** Evidência: `tests/catraca.py:1899` (regex com `re.M` sobre o corpo cru) e `:1924` (`listados` sem limpeza); a própria catraca já tira `<!--.*?-->` antes de ler o corpo em `tests/catraca.py:1848` e `:2128`. Caminho: quem escreve o corpo do PR `homolog` → `main` (o time, depois de R1) põe a linha do PR rotulado num comentário HTML; a catraca fica verde e o dono, que mescla pelo corpo renderizado, não vê a regra afrouxada. É exatamente o critério de reversão da emenda (regra afrouxada fora da lista). Severidade: alta (o controle existe para o dono ver a lista). Correção mínima: em `faltas_da_lista_da_main`, `corpo = re.sub(r"<!--.*?(-->|\Z)", "", corpo, flags=re.S)` antes do `findall`, com teste para comentário fechado, sem fecho e de várias linhas. Esforço P. Dono: autor do PR (tech-lead).

**A2.** Evidência: `tests/catraca.py:1917-1921` (`git log` de base..head, `NUMERO_DE_PR.findall` nos assuntos) e `:1926-1931` (só os citados são consultados); `bin/forge-fechar` já lista pelo rótulo (`gh pr list --label afrouxa-regra`), a catraca não. Caminho: o time mescla na develop um PR rotulado com assunto sem `#n` (o assunto do merge é editável); o merge commit entra em base..head, mas o número não aparece e a catraca não o consulta. Severidade: média-alta (pede ato deliberado do time, que é quem mescla na develop e escreve o corpo da main). Correção mínima: candidatos = citados ∪ PRs fechados com o rótulo `afrouxa-regra` (`/repos/{repo}/issues?labels=afrouxa-regra&state=closed`, paginado com `TETO_PAGINAS`, falha fechada acima dele ou sem resposta), mantendo `rotulado_da_versao` como filtro; teste com o assunto sem `#n`. Esforço M. Dono: autor do PR (tech-lead).

**A3.** Evidência: `tests/catraca.py:1905` (labels do PR no momento da conferência). Caminho: rótulo removido do PR já mesclado antes do PR da main. A remoção passa por `exigir_dono` em `hooks/conformidade.py:3755` (conta do gh igual à do dono), o que estreita mas não fecha, porque depende de qual conta o time usa. Severidade: média. Correção: considerar rotulado o PR cujo último evento `labeled`/`unlabeled` de `afrouxa-regra` antes de `merged_at` é `labeled` (`fonte.eventos`, já usado em `linha_do_rotulado`), com falha fechada sem eventos. Esforço P a M. Dono: autor do PR.

**A4.** Evidência: `bin/forge-fechar:1809-1812`. Caminho: título do PR da develop com `<!--` no motivo; a linha gerada abre comentário no corpo da main e esconde as linhas seguintes, e cada uma continua casando a regex (S3). A1 corrigido fecha o efeito na catraca; A4 evita que a ferramenta produza o corpo enganoso. Severidade: baixa depois de A1. Correção mínima: se o motivo tiver `<`, `>` ou crase, seguir para a linha de preenchimento à mão. Esforço P. Dono: autor do PR.

**Perguntas do brief, sem achado:**
- Número repetido: `listados` é conjunto; repetir a linha não cobre outro número; `#012` no corpo não cobre `#12` (sonda local: rc 1). Só aperta.
- Falha fechada: `FonteGithub.pull` devolve None em qualquer erro da API (limite de taxa incluso) e vira falta (`tests/catraca.py:1928-1929`); sem o PR atual, a base vem de `GITHUB_BASE_REF` só com a fonte da API e a falta é "incompleta" (`:1940-1944`, teste `test_api_sem_o_pr_atual_decide_pela_base_do_actions`); exceção vira falta (`:1949-1950`). O caminho sem conferência (fonte None) exige faltar `GITHUB_TOKEN`, `GITHUB_REPOSITORY` ou `PR_NUMBER`, que `catraca.yml` sempre define, e `--eventos`/`--mesclados` não são passados no workflow. O workflow reroda em `edited`, então tirar a linha depois do verde reavalia. Lembrete: o workflow roda a catraca da base, então o controle só vale no PR da main depois que este código chegar à main.
- Limite de 100: acima dele, falta (falha fechada, `:1922-1923`). Até 100 GETs na lista e até 100 na lista informativa dos rotulados cabem na cota do token do Actions e no timeout de 10 min; estouro de cota ou de tempo deixa a catraca vermelha. O custo é só operacional (versão com mais de 100 citados, ou citação de issue, que a API não devolve como PR, segura o PR da main), não de segurança.
- Só aperta: `conferir_lista_da_main` devolve o rc recebido ou 1, nunca menos (o rc 3 de espera vira 1 com falta); 20 → 100 em `rotulados_da_leva` só amplia a lista informativa; a guarda do mutante de `tests/mutantes/acelera-p3c-rotulados-funcao.json` segue a mesma comparação com o novo nome; o teto do corpus (+96 passos) é custo registrado pelo time, não afrouxa controle; em `bin/forge-fechar`, o `// "-"` mantém o oid ausente no "não li" (`git merge-base` falha com código fora de 0 e 1) e o título só passa por regex, sem `eval`.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Sondas rodadas localmente sobre a classe `ListaDaMain` do próprio PR (scripts no scratchpad, fora do repositório) e sobre a função `item_da_lista` extraída de `bin/forge-fechar`. Varredores de segredo, SAST e de workflow ausentes do PATH desta estação: lacuna registrada, sem efeito no diff (sem segredo nem workflow tocados).
