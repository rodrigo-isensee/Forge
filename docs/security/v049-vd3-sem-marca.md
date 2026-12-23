---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-vd3-sem-marca
commit: 728039d7ae70c04c84621640429df7c28f1ebd82
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-21
---
# Review de segurança: v049 (PR 1641, VD3-SEM-MARCA)

Escopo: `bin/forge-check` (`copias_de_estado`, `e_o_forge`, `cache_vazio`, `comparar_com_o_cache_do_projeto`, `ler_o_cache`, `autorias`), `tests/test_vd3_sem_marca.py`, as specs de `tests/mutantes/v049-vd3-sem-marca*.json` e a medida do corpus, de `7c1ae84b` a `728039d7`. Matriz de ataques: `docs/kanban/ataques-vd3-sem-marca-2112.md` (A1-A8) e `docs/kanban/varredura-run-raiz-2112.md` (P1, P2, P10, P11), no clone do quadro.

## Gatilhos
Gatilhos: guarda de versão VD-3, prova de autoria do `pr`.

## Achados

## Sondas

## Detalhe dos achados
Conferência da matriz (cada dimensão com teste no arquivo novo, rodado nesta cópia: `tests.test_vd3_sem_marca` e `tests.test_qa_doutor_034`, 40 testes, OK):
- A1-A5, A7: a prova se procura em `copias_de_estado` (`bin/forge-check:2919`), nunca pelo marcador; `comparar_com_o_cache_do_projeto` (`bin/forge-check:13614`) só usa o `.forge/versao` no ramo sem cache. Testes em `tests/test_vd3_sem_marca.py:96-140`.
- A2/A3 (cache que não é arquivo): `ler_o_cache` (`bin/forge-check:13628`) devolve `erro`, não `ok`; `test_cache_que_e_pasta_nao_vale_ok`.
- A6/P1, P2: `raiz_principal` acha a principal pela pasta comum do git; `test_a6_p1_worktree_ligada_em_forge_wt` (`:125`) e `test_p2_worktree_ligada_fora_de_forge_wt`.
- P10 (A6b, clone da área): o candidato `<P>` entra pelo marcador de `<P>` ou pela prova do doutor dele, então tirar o marcador de `<P>` não tira o candidato (`test_p10_clone_sem_o_marcador_do_projeto`); com mais de um cache vale o mais grave (`max` por `GRAVIDADE_DO_CACHE`), e o `{}` do clone não cala a prova de `<P>` (`test_p10_clone_com_placeholder_proprio_vale_o_mais_grave`).
- P11 (A9): `autorias` (`bin/forge-check:1552`) lê primeiro a pasta de controle de `<P>`; antes do PR o clone lia só o próprio arquivo, então o candidato a mais só aperta.
- A8: `e_o_forge` (`bin/forge-check:13542`) é falso com prova não vazia em qualquer cópia de estado; a lista de marcadores contém `raiz_principal(raiz)` nos dois ramos de `copias_de_estado`, então o `e_o_forge` nunca fica verdadeiro onde antes era falso.

`cache_vazio` (`bin/forge-check:13602`, E1.3215) não reabre ataque. Ele só entra no `e_o_forge`; a VD-3 do projeto lê o cache por `ler_o_cache`, que não o consulta. Um cache que carrega a prova (`defasado: true`) nunca é vazio, então o `e_o_forge` fica falso e a guarda bloqueia; quando o cache é vazio, não há prova a perder, e o modo Forge só troca `ok` por aviso. O conteúdo `[]`, `0`, `false`, link, pasta, FIFO e texto ilegível não contam como vazios. O agente não grava o cache do projeto (`denyWrite` do PR 1631), e o do clone só soma candidato. Sondas desta etapa (`python3 -I`, `forge-check` do head por `SourceFileLoader`, projeto temporário no scratchpad, `avaliar_versao` com `cmd=pr`; resultado em `(comparar, e_o_forge, nível)`):
- controle com prova: `(atrasada, False, bloqueio)`;
- A1+A8 com o cache `{}`: `(ok, True, aviso)`; com `null` ou vazio: `(erro, True, aviso)`; nos três casos não há prova a perder;
- A1+A8 com a prova, inclusive com brancos em volta do JSON: `(atrasada, False, bloqueio)`;
- A1+A8 com `[]` ou `0`: `e_o_forge` falso (não vazio), `aviso` por cache ilegível;
- clone da área com A1 no clone e em `<P>`, manifesto `forge` e `{}` no clone, prova em `<P>`: `(atrasada, False, bloqueio)`.

No clone do Forge, um cache não vazio gravado à mão tira o modo Forge (catraca, checks exigidos). Isso não é capacidade nova: criar `.forge/versao` no clone já fazia o mesmo, e a escrita em `.forge/run/` é barrada pelo hook `conformidade` em qualquer lugar. O doutor não grava `versao-nova` no clone do Forge (`hooks/doutor.py:352`, `hook.projeto` sem `clone_do_forge`).

Dimensão nova da matriz, fora do cartão e anterior ao PR (vai para o plano em cartões, sem correção pontual aqui). **A6d:** uma cópia do projeto fora de `.forge/wt` (`git clone` no `$TMPDIR`, ou `<F>/.forge/wt/x` com `<F>/.forge/versao` forjado, ou cópia de pasta sem `.forge/run`) não tem prova em nenhuma `copias_de_estado`. Sonda: as três dão `(ok, False, None)`, tanto no head quanto na base. Caminho de ataque: o agente no sandbox do projeto clona o projeto no `$TMPDIR` e roda o `forge-check pr` lá, com a ferramenta atrasada. Severidade: média (o mesmo ganho de A1, nada novo). A prova de atraso diz respeito ao plugin da máquina, não ao projeto, por isso não há correção por caminho de projeto.

## Plano em cartões
- A6d (média, dono `forge:tech-lead`, com o `forge:software-architect` no desenho, esforço M). O doutor também grava a prova de atraso num lugar da máquina sob `denyWrite` (por exemplo, ao lado de `~/.forge/maquina`, que o modelo já nega), indexada pela versão do plugin. A VD-3 lê essa prova junto com as `copias_de_estado`, e o candidato a mais só acrescenta prova. Testes: abuso A6d nas três formas acima. Legítimo: máquina sem a prova, ou prova de outra versão, dá `ok`. Mutante: tirar o candidato da máquina.

## Riscos aceitos e ferramentas
Nenhum risco aceito. CI do head do PR (`752f54ff`, o revisado mais os commits de parecer do QA e do review) verde, fora dos checks que esperam o parecer ou o rótulo. Ferramentas: leitura estática, sondas locais passivas no scratchpad e os testes novos rodados aqui. `gitleaks` não foi preciso, porque o diff não toca segredo nem configuração.
