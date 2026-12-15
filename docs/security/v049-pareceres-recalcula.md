---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-pareceres-recalcula
commit: 28d1f8e3d34600f620e6297ec65b69969f367485
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-14
---
# Review de segurança: v049 (E1.2270, PR 1501: pareceres.yml reexecuta o job de pareceres no evento status)

## Gatilhos
Gatilhos: workflow de CI com permissão de escrita (`actions: write`), controle do Forge (portão de pareceres).

## Escopo e verificação
- ci: 28d1f8e3d34600f620e6297ec65b69969f367485 verde (suíte 10/10, instalação, verificações longas, mutação das specs do diff, teto de pulados e `bateria (pareceres)` verdes; pendentes só `bateria (espera parecer)` e `catraca (espera rótulo)`, que esperam o parecer e o rótulo).
- Diff `develop...28d1f8e3` lido inteiro: `.github/workflows/pareceres.yml` (59 linhas), o teste novo, a spec de mutantes e o fragmento do changelog. Lido junto o job `pareceres` do `.github/workflows/ci.yml:641-772`, que é o que a reexecução roda.
- Teste novo rodado na cópia de revisão: 8 testes, 19 subtestes, OK.

## Leitura
1. **Quem dispara o evento `status`.** Só quem grava status no repositório base: colaborador com escrita ou app com `statuses: write`. Um fork não grava status no repositório base, e o token de um run de PR de fork é só leitura; status criado pelo token do próprio Actions não dispara workflow. No fork, o evento roda o arquivo do fork sobre o fork e nada alcança no base. Além disso, o evento `status` roda só o arquivo da branch padrão (`pareceres.yml:12`): um PR não altera o fluxo que o dispara.
2. **Nome de status forjado.** O `if:` (`pareceres.yml:28`) só filtra por prefixo, e o `case` (`pareceres.yml:47-50`) aceita os quatro contextos exatos; `parecer-review-x`, `parecer-outro` e estado não verde saem sem chamar a API (teste `test_status_que_nao_e_parecer_ou_nao_e_verde_nao_chama_nem_a_api`). Quem forjar um status precisa de escrita e só obtém uma releitura: o veredito é do script da base no job (`ci.yml:726-768`), que lê os status de parecer de cada commit com o autor (`ci.yml:715`) e confere a autoria. Forjar o status não forja parecer verde.
3. **Run de outro head ou de outra branch.** O run vem de `head_sha` igual ao `sha` do evento, `event=pull_request`, e `head_repository` igual ao repositório (`pareceres.yml:51-52`): run de fork nunca é reexecutado. O `sha` é validado pela plataforma ao criar o status. O mesmo `sha` em dois PRs do repositório leva ao run mais novo desse `sha`, e o job relê os pareceres desse mesmo commit. Reexecução reaproveita o evento, o `GITHUB_SHA` e as permissões do autor original, e não as do bot: não há escalada. O id do job só segue com dígitos (`pareceres.yml:58`).
4. **Vazamento da permissão.** Um job só. O `permissions:` do job substitui o do topo, e `actions: write` fica restrito a ele (`pareceres.yml:31-32`). Não há checkout, ação de terceiros nem segredo. O `ci.yml` segue sem escrita. Toda entrada do evento (`sha`, `context`, `state`) entra por `env:` e nunca no `run:` (`pareceres.yml:36-43`). No `concurrency.group`, o `sha` só forma a chave.
5. **Sondas do filtro (jq local, entrada do teste):** um nome com espaço a mais, `bateria (pareceres) `, não é escolhido. Dois jobs com o nome levam ao primeiro. Um id `1;x` passa pelo filtro, mas o `case` da linha 58 o barra (`exit 1`). O pareceres verde com o agregador `bateria` verde não gera nada. Run de fork e lista vazia dão saída vazia.
6. **Mutação dos guardas (sondas na cópia de rascunho):** sem a condição `head_repository` da linha 52, os 8 testes seguem verdes. Com `$p.id` trocado por `.[0].id` na linha 43, que reexecutaria o primeiro job do run, também. Motivo: o `gh` falso do teste ignora o `--jq` e devolve run e job já filtrados. Os dois filtros que sustentam "só o run do repositório" e "só o job de pareceres" ficaram sem teste que os rode (A1, A2).

## Achados
- A1 (recomendado) .github/workflows/pareceres.yml:52 · o guarda de fork (`head_repository.full_name == env.REPO`) não tem teste que o rode: o gh falso ignora o --jq, e removê-lo deixa os 8 testes verdes; rodar o filtro sobre um run de fork e acrescentar o mutante que o remove
- A2 (recomendado) .github/workflows/pareceres.yml:43 · o FILTRO_JOB não roda em teste nenhum (o gh falso devolve o id pronto), e trocar `$p.id` por `.[0].id` deixa os 8 testes verdes; rodar o filtro sobre uma lista de jobs (espera, falha, verde pronto, nome parecido) e acrescentar o mutante

## Sondas

## Detalhe dos achados
- **A1.** Evidência: `pareceres.yml:52`; `tests/test_pareceres_recalcula.py:20-25`, onde o `gh` falso imprime `$RUN` sem aplicar o `--jq`. Caminho: hoje nenhum, porque o guarda está lá. O risco é a regressão silenciosa. Sem ele, um status de parecer posto pela dona no `sha` de um PR de fork faria o bot reexecutar o run de fork, que fica fora do desenho. Severidade: baixa. Correção mínima: no teste, o `gh` falso passa a aplicar o filtro do `--jq` (o jq do runner) sobre um JSON de runs com `head_repository` de fork e do próprio repositório. Na spec `tests/mutantes/v049-pareceres-recalcula.json`, entra um mutante que remove `and .head_repository.full_name == env.REPO`. Esforço: P. Dono: autor do PR, com o `qa-engineer`.
- **A2.** Evidência: `pareceres.yml:43`; `tests/test_pareceres_recalcula.py:20-25`. O estático só conta a ocorrência de `select(.name == "bateria (pareceres)")` (`:117`). Caminho: regressão que reexecuta outro job do run (por exemplo, uma parte da suíte), contra o "só o job de pareceres" do desenho. Severidade: baixa. Correção mínima: rodar `FILTRO_JOB` com o jq sobre listas de jobs com quatro casos:
  - pareceres verde com o agregador em espera: devolve o id;
  - pareceres vermelho: devolve o id;
  - pareceres verde com o agregador pronto: saída vazia;
  - nome parecido com espaço a mais: saída vazia.

  Mais um mutante na linha 43. Esforço: P. Dono: autor do PR, com o `qa-engineer`.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Faltam no PATH desta estação as ferramentas de varredura de workflow, de lint de workflow e de segredos (lacuna registrada). A leitura do diff foi manual e as sondas usaram o jq local. O diff não traz segredo nem dependência nova.
