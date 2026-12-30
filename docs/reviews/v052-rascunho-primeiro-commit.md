---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-rascunho-primeiro-commit
commit: 8c982feae25cd3fcf336aeffd376fa6a709dd5a5
parecer: reprovado
revisor: forge:tech-lead
data: 2026-12-30
---
# Review: v052, E900.1317 (PR 2033, rascunho no primeiro commit)

Reprovado. O desenho está certo e nenhum controle do merge enfraquece, mas a suíte do CI está vermelha em três partes por causa deste diff, e o `--revisao` pode declarar pronto um head que não conferiu. As correções são pequenas.

afrouxamento real: não. O merge segue exigindo CI, catraca e pareceres. O risco que sobra é uma revisão começar sem a linha `Revisão: pronto`, que só o texto do fluxo exige.

## Achados
- A1 (bloqueante) agents/tech-lead.md:26 · CI vermelho (suíte, parte 3/10), reproduzido: `VerificadoresDoAutor` exige o trecho "Antes do push", trocado por "Antes do `--revisao`". Correção: "Antes do push final, o autor roda", sem mexer no teste.
- A2 (bloqueante) agents/tech-lead.md:17 · CI vermelho (suíte, parte 2/10), reproduzido: `test_modelos_citados` exige por extenso a cláusula do modelo de parecer no Forge, encurtada para "sob `templates/projeto/`". Correção: devolver a frase da develop.
- A3 (bloqueante) tests/test_abrir_pr_primeiro_commit.py:20 · CI vermelho (suíte, parte 6/10), reproduzido: `LeituraEstatica` recusa git com `self.env` não montado no módulo. Correção: `env=sem_manutencao(self.env)`, importado de `ambiente_git`.
- A4 (bloqueante) bin/forge-abrir-pr:329 · O head da linha `pronto` é lido no fim: commit enviado durante a conferência sai como pronto sem ter sido conferido (S4). Correção: guardar o head no início, recusar se mudou, escrever o guardado; com teste e mutante.
- A5 (recomendado) bin/forge-abrir-pr:329 · `gh pr edit <branch>` não confere se o PR está aberto: com o PR da branch já mesclado, o `gh pr view <branch>` devolve o mesclado, e a edição deve cair nele. Não executei a edição. Sugestão: exigir `state` OPEN antes.

## Sondas
- S1 · test_forge.VerificadoresDoAutor · espera: verde · obtido: falha, 'Antes do push' ausente de agents/tech-lead.md
- S2 · test_modelos_citados · espera: verde · obtido: 2 falhas, falta a cláusula do modelo em agents/tech-lead.md
- S3 · test_ambiente_git.LeituraEstatica · espera: verde · obtido: falha em test_abrir_pr_primeiro_commit.py:20, `self.env` não é montado com sem_manutencao
- S4 · forge-abrir-pr --revisao, com commit de spec quebrada enviado entre a conferência dos mutantes e a do remoto · espera: rc 1, sem gh · obtido: rc 0 e `Revisão: pronto` no head novo; a segunda rodada nesse head sai com 1, falta de mutante

## As correções cabem
Apliquei A1 a A4 numa cópia descartável. Os testes citados em A1 e A2, os 7 do módulo novo e os de teto e de texto dos agentes passaram, 31 ao todo, e a S4 passou a sair com 1, sem chamar o `gh`. O teste de A3 passou com a correção numa rodada anterior.

O `agents/tech-lead.md` está perto do teto de 8.615 caracteres: devolver A2 estoura. O que coube, sem perder regra:

- linha 38: "- PR nasce em rascunho no 1.º commit com o módulo verde (`forge-abrir-pr --primeiro-commit`); `--revisao` libera o review; `gh pr ready` só com pareceres aprovados no head."
- linha 40: "- Espera de PR: `esperar-estado`."

## Onde foi parar cada conferência adiada
| Conferência | No `--revisao` | No CI |
|---|---|---|
| Mutantes das specs do diff | sim | sim, job `mutação (specs do diff)`, que executa os mutantes |
| Specs de fora que vigiam arquivo do diff | sim | não: o job lista só as specs que o diff adiciona ou edita |
| Catraca, regras | sim | sim, `catraca (conferência)` |
| Catraca, texto do PR | sim | sim, no mesmo job, para a develop |
| Brief, remoto e conflito | sim, e também na abertura | não se aplica |

O que o autor diz das specs de fora confere: a força é a de hoje. Antes, ela já dependia de o autor abrir o PR por esta ferramenta, e o fechamento também abre PR sem essa conferência. Sem as opções novas, a ordem das conferências e a chamada do `gh` são as mesmas.

## Textos encurtados
Fora A1 e A2, nenhuma regra se perdeu:

- "nunca só pelos checks" está na skill `esperar-estado`, para onde a linha aponta;
- "a forma é da ferramenta" e o conferente opcional estão em `R-BRIEF`, e o conferente segue no corpo da skill;
- `gh pr ready` segue preso aos pareceres aprovados no head;
- "após o 1.º" em `R-CUSTO` só abre espaço para o envio inicial que a ordem do dono pede.

`docs/fechamento-integrador.md:33` ainda diz para não abrir PR só para ver o CI. Não bloqueia este PR: nenhuma ferramenta lê a frase, e o ajuste já tem etapa própria (E900.1320).

## CI
Lido em `8c982feae25cd3fcf336aeffd376fa6a709dd5a5`, rodada concluída: vermelhos as partes 2, 3 e 6 da suíte e o agregador `bateria`; os outros jobs, verdes ou pulados. Por isso não há linha de CI verde.
