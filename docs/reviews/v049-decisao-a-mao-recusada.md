---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-decisao-a-mao-recusada
commit: c35e4d7867b3303f0e399bc3446fb478d4a3c49b
parecer: reprovado
revisor: forge:tech-lead
data: 2026-12-18
---
# Review: v049 (E1.2768, PR 1579, revalidação da volta E1.2757)

## Achados
- A1 (bloqueante) hooks/conformidade.py:1906 · S3/S4 só fecham com a frase na escrita: pelo link simbólico, o Edit que tira `nota: ` de `nota: DECISÃO DO DONO: sim` pelo nome do pedido dá rc=0 (o `alvo` já vem resolvido e o regex não casa); idem pelo nome de fora e no link duro sem linha protegida (S1-S3).

## Sondas
- S1 · o pedido p6 do fixture, na pasta de pedidos dele, link simbólico para `src/fora.md` com `nota: DECISÃO DO DONO: sim`; Edit no pedido p6 do fixture, pelo nome da pasta de pedidos, de `nota: ` para vazio · espera: 2 · obtido: 0
- S2 · o mesmo link; o Edit pelo nome de fora, `src/fora.md` · espera: 2 · obtido: 0
- S3 · o pedido p7 do fixture, na pasta de pedidos dele, link duro de `src/fora.md` (sem linha protegida) com a mesma linha; Edit em `src/fora.md` de `nota: ` para vazio · espera: 2 · obtido: 0 (controle: o mesmo Edit no pedido p1 real do fixture, com a linha citada, dá 2)

## Parecer
Reprovado no head `c35e4d78`, revalidação da volta E1.2757. afrouxamento real: não.

**Delta lido** (`forge-check parecer delta docs/reviews/v049-decisao-a-mao-recusada.md`, intervalo `e761c13a..c35e4d78`, no domínio: `bin/forge-testes`, `changelog.d/v049-decisao-a-mao-recusada.md`, `hooks/conformidade.py`, `tests/apoio_volta_unica.py`, as seis specs `tests/mutantes/v049-decisao-a-mao-recusada*.json`, `tests/provas/v0479-corpus-custo.md`, `tests/test_decisao_a_mao_recusada.py`, `tests/test_testes_tocados.py`). Nada fora dele foi relido.

**S1 (o carimbo que só o `forge_dono` lê): coberto.** `linhas_de_decisao` passa a ser a união do leitor com as linhas do `split("\n")` que o `LINHA_DO_REGISTRO` conta com `frase == DECISÃO DO DONO`. O módulo é carregado da mesma cópia do plugin, só quando a linha tem a frase, e falha fechado: se não carrega, qualquer linha com a frase conta. O gerador novo (carimbo × marcador × fim, mais de 200 linhas que o `forge_dono` conta) e os dois testes da falha fechada provam isso.

**S2 (Edit com aspas retas): coberto.** Se o literal não casa, o hook troca as aspas curvas pelas retas nos dois lados e tenta de novo; se ainda não casa e o pedido cita a frase, recusa. Os dois casos de recusa e os três livres (aspas dos dois lados, MultiEdit) cobrem o ramo; o Write com `content` nulo não entra nele.

**Caso livre do p1 para o p2: correto.** Com a recusa na dúvida do S2, o Edit com `old_string` ausente no `p1` (que cita a frase) agora recusa. Isso é mais estrito e não tem efeito, porque a ferramenta não aplica esse Edit. O caso livre segue provado no `p2`, sem a frase.

**S3/S4 (pedido por outro nome): incompleto, A1.** `pedido_por_outro_nome` só é chamado quando a escrita traz a frase, e o `alvo` que chega já está resolvido (`realpath_pela_pasta`, `hooks/conformidade.py:2700`). Por isso, o Edit que cria a decisão tirando o prefixo, como no A9, passa pelo link simbólico do pedido, mesmo pelo nome `docs/pedidos/`. O teste `test_pedido_por_outro_nome_bloqueia` cobre só o Write com a frase. A precondição (o link no lugar) é a mesma desse teste. Sugestão: casar o regex também no caminho antes do `realpath` e, quando a escrita não traz a frase, usar a frase no texto do `alvo` como portão do `glob`, com um caso de cada sonda.

**Mapa do `bin/forge-testes`:** a entrada de `bin/forge_dono.py` fica antes de `bin/forge` e roda `RODAM_OS_HOOKS` mais os testes do módulo; `test_forge_dono_roda_quem_roda_os_hooks` a prova.

**MEDIDA_DO_CORPUS:** 7177351 + 2710 = 7180061; 29895 sobre 7150166 dá +0,418%, dentro da alçada de +0,5% das ordens em vigor do dono. A conta confere. O delta foi medido no Python 3.14 e o CI confere no 3.12, mas o run do `c35e4d78` foi cancelado e o do descendente estava pendente na leitura.

**Mutantes:** `forge-mutante --cobertura --base e761c13a` deu todas as guardas do delta cobertas, uma por linha (`hooks/conformidade.py` 1786, 1789, 1790, 1799, 1880, 1882, 1884, 1896, 1906, 1913, 1916, 2700, em `-4.json`, `-5.json` e `-6.json`), além das specs antigas reescritas para a guarda nova. As specs `-3` e `-6` estão verdes no CI; as outras estavam pendentes. Rodado nesta revisão: `python3 -m unittest tests.test_decisao_a_mao_recusada` e o teste novo do mapa, 17 OK.

**Afrouxamento real: não.** O delta só acrescenta recusas, e nenhum item de `invariantes` muda.

**CI.** O run do `c35e4d78` (50283697951) foi cancelado. O descendente `398db5a2` só muda `docs/devops/` (parecer), mas o CI dele estava em andamento na leitura. Sem CI verde a gravar; o veredito sai pelo A1.
