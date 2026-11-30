---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-fechar-pr-main-rotulos
commit: 2e3903f9b57a7cf59ba0ec4688c603c924c55cbf
parecer: aprovado
revisor: forge:tech-lead
data: 2026-11-29
---
# Review: v048 (E14.466, PR #1022, 1.ª rodada no head 2e3903f9)

Item revisado: E14.428 (PR-MAIN-CITA-ROTULOS). `itens_com_rotulo` em `bin/forge-fechar` lista os PRs mesclados na develop com o rótulo afrouxa-regra cujo merge commit está na origin/homolog e fora da origin/main; o corpo do PR homolog -> main (passo V3) ganha a linha "Itens da versão com o rótulo afrouxa-regra", com "nenhum" quando não há item e "não li (confira à mão)", mais aviso no stderr, quando a leitura falha.

## Achados
- A1 (recomendado) bin/forge-fechar:1649 · o merge-base que falha por objeto desconhecido (código 128) é lido como "fora da homolog" e o item some sem aviso; o teste fixa esse caso como exclusão. Separe o código 1 do 128 e caia no "não li" com aviso, como a leitura do gh já faz.

## Verificações
- ci: 2e3903f9b57a7cf59ba0ec4688c603c924c55cbf verde
- CI: `gh pr checks 1022` com rc=0; o run 46285151023 tem headSha 2e3903f9b57a7cf59ba0ec4688c603c924c55cbf e conclusão success (suíte 1/5 a 5/5, instalação, passos, verificações longas e teto de pulados verdes). Suíte inteira não rerrodada.
- Teste novo, rodado à mão com o ambiente limpo: `tests.test_fechar_corte.Corte.test_pr_da_main_cita_os_itens_com_afrouxa_regra` OK.
- Mutantes declarados (`tests/mutantes/v048-fechar-pr-main-rotulos.json`, 1 processo): os 5 morreram, nas guardas `bin/forge-fechar:1644` (filtro pelo rótulo), `:1646` (leitura que falha avisa), `:1649` (merge commit na homolog), `:1650` (merge commit já na main fica fora) e `:1653` (o "nenhum").
- Guardas do diff: as linhas de guarda mudadas são as cinco acima, uma declaração cada; o `|| die` do V3 não mudou. `forge-mutante --cobertura --base 1e2ac345` diz só "não coberto: bin/forge-fechar" (shell, informativo, rc=0).
- `shellcheck bin/forge-fechar`: limpo.

## Leitura (checklist)
- Escopo: um comportamento, cerca de 20 linhas de código, dentro do teto H1; o cabeçalho do script e o fragmento do changelog acompanham.
- Leitura pelo rótulo e não pelo título: a busca usa `--label afrouxa-regra`, e o gh falso devolve um item a mais quando o rótulo exato não vem na linha de comando, que o corpo não pode citar (checklist 12: o falso confere o nome exato).
- Falha de leitura sem silêncio: `ler` com três tentativas; ao falhar, aviso no stderr e "não li" no corpo; o subteste prova as duas saídas.
- Correção do filtro: a main recebe a homolog por merge commit (`git log --first-parent origin/main` mostra os merges de homolog), então os itens das versões anteriores são ancestrais da main e ficam fora; o V1 já busca develop, homolog e main antes do V3. Lista vazia e linha sem merge commit caem no `continue`, sem item fantasma.
- O `--limit 500` cobre com folga a contagem atual de PRs com o rótulo; não é achado.
- Commit único, Conventional Commits em português, com a etapa.

## Parecer
Aprovado. O item faz o que o E14.428 pede, com teste de comportamento dos três ramos (lista, nenhum, não li), mutantes mortos em todas as guardas novas e CI verde no head. O A1 é recomendado, vira cartão depois do merge: na prática o V1 traz todo o histórico da develop, então o objeto desconhecido não ocorre no fluxo normal.
