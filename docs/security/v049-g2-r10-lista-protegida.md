---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-g2-r10-lista-protegida
commit: e5ad31778ed80b71f54a5018440cc38b74450de4
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-11
---
# Review de segurança: v049, PR 1403 (G2 R10, lista fechada em PROTEGIDOS), revalidação

E1.1551, volta por delta: `forge-check parecer delta` de 4d097b4b..e5ad3177 (rodada anterior no git, commit 4d5a972e). No domínio: `bin/forge-fechar`, `tests/test_catraca.py`, `tests/test_fechar_agregado.py`; fora: as duas specs de `tests/mutantes/`.

Gatilhos: controle do Forge (catraca, PROTEGIDOS, forge-fechar), governança de contribuição (R-CONFORMIDADE, ADR 0008).

- ci: e5ad31778ed80b71f54a5018440cc38b74450de4 verde

CI lido: run 48815939267 (pull_request, headSha e5ad3177, success: as 10 partes da suíte, instalação, bateria (passos/pareceres/verificações longas/python 3.14), teto de pulados) e run 48816084412 (`catraca` e `catraca (conferência)`, success). Só `bateria (espera parecer)` pendente, à espera deste parecer.

## Achados

## Sondas

## Detalhe dos achados
A1 da rodada anterior (bloqueante, `bin/forge-fechar:2472`, literal do caminho): **fechado**. O 3b lê `LISTA_FECHADA` de `bin/forge_pareceres.py:23` pela árvore sintática (`bin/forge-fechar:2474-2479`), sem literal no script; `tests/test_fechar.py` (lista de controles não copiada no script) passa local e na parte 6/10 do CI. Não houve exceção no teste.

Leitura sem execução: `python3 -I`, só `ast.parse` sobre o arquivo de `${eu%/*}` (o diretório real do script, `pwd -P`, `bin/forge-fechar:332`); módulo com efeito colateral no topo não roda (sonda abaixo). O valor entra entre aspas em `"$base_2b:$lista_fechada"`: aspas ou `;` no valor não chegam ao shell.

Falha fechada (`|| die` antes de qualquer merge), sondas locais com o leitor extraído das linhas 2474-2477 do head:
- módulo real: rc=0, `.github/pareceres-lista-fechada.json`;
- arquivo ausente: rc=1; outro nome (`OUTRA = ...`): rc=1; valor vazio: rc=1; não-string (`= 1`): rc=1; anotado (`LISTA_FECHADA: str = ...`): rc=1; atribuição encadeada: rc=1; dentro de `if`: rc=1; f-string: rc=1; erro de sintaxe: rc=1;
- módulo com `os.system("touch ...")` no topo: rc=0 e nenhum arquivo criado (não executa);
- valor com `"` e `;`: lido literal, sem efeito no shell.
Comportamento ponta a ponta: `test_d3_sem_lista_fechada_no_leitor_unico_para_antes_do_merge` (rc=1, mensagem do 3b, merge vazio) e `test_sem_a_lista_o_passo_nem_roda`; mutantes da guarda em `tests/mutantes/v049-g2-r10-lista-protegida.json` (ramo `develop` e o `|| die`).

Ataques já fechados não reabrem:
- forjar a constante: `bin/forge_pareceres.py` está em PROTEGIDOS (`tests/catraca.py:50`), então mudar o caminho pede o rótulo, mais forte que o literal antigo no `bin/forge-fechar` (só SENSIVEIS); o T8 (`tests/test_catraca.py`, `test_t8_os_leitores_usam_o_caminho_protegido_e_o_fechar_o_le_do_leitor_unico`) prende `forge_pareceres.py` e `hooks/conformidade.py` a exatamente uma atribuição igual à lista, o que também barra a atribuição duplicada (o AST pega a primeira, o módulo valeria a última);
- arquivo ausente e outro nome: param no 3b (acima);
- o ramo só para a develop: sem ele, o vazio viraria `"$base_2b:"` (a árvore raiz) e o 3b rodaria sem a lista; o mutante do ramo é morto pelo teste citado.
O resto da rodada anterior (S1 a S8, A1 a A5 e D1, D2, D4 a D6 da E1.1542) fica no git; o delta não toca `tests/catraca.py` nem `hooks/conformidade.py`.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Suíte inteira não rodada (lida no CI). Rodados à mão: `test_fechar_agregado`, as duas classes da lista em `test_catraca` e o teste de `test_fechar` do A1 (20 testes, OK). Sem ferramenta externa.
