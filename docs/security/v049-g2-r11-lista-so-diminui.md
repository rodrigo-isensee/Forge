---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-g2-r11-lista-so-diminui
commit: 93ee1073bc3c4d2b93706b42eae845e55aae9b51
parecer: aprovado
afrouxa: não
revisor: forge:security-engineer
data: 2026-12-20
---
# Review de segurança: v049 (E1.3166, PR 1630, R11 do G2: a lista fechada só diminui)

Gatilhos: controles-do-forge (`tests/catraca.py` em `PROTEGIDOS`), autorizacao (qual caminho um PR segue para fazer contar um parecer).

- ci: 93ee1073bc3c4d2b93706b42eae845e55aae9b51 verde (CI run 50703614021 success no head, suíte 10/10 e baterias). Pendentes só "bateria (espera parecer)" e "catraca (espera rótulo)", à espera dos pareceres e do rótulo do dono deste head.

Lido: o diff inteiro do head contra a base 1d6dff5b (`tests/catraca.py:1346-1384` e `:1404`, os testes `ListaFechadaSoDiminui` em `tests/test_catraca.py`, as duas specs de mutantes em `tests/mutantes/` e o fragmento do changelog), mais a fiação no CI: `catraca.yml:59-67` roda o script da base com `--base HEAD^1` e head `HEAD`, que é o merge de teste. Com isso, b é `HEAD^1` (`base_efetiva`, `tests/catraca.py:196`), L_m é a árvore do merge e L_h é `HEAD^2` (`ponta_promovida`, `:2083`). É a regra pedida na seção 3 de `docs/security/ameacas/v049-g2-parecer-status-v0.md`.

## Afrouxa
`afrouxa: não`. Em `tests/catraca.py`, o diff só acrescenta: a regra nova e a soma dela em `_violacoes_das_regras` (`:1404`). Nenhuma regra, guarda ou exceção sai nem fica mais branda. Nos testes, nenhuma linha sai (205 acrescentadas). O rótulo segue exigido pelo arquivo protegido, e a decisão é do dono (R-CONFORMIDADE, R-DECISAO).

## Pergunta fixa do G2
Quem pode gravar ou fazer contar um status aprovado, e por qual caminho? O R11 não muda a resposta da seção "Pergunta fixa" do modelo de ameaças (M1.1, M1.2, M1.3, lacuna T4):
- o status só é gravado por quem tem escrita no repositório, e só conta o da dona;
- o comentário só conta o da dona, com `html_url` igual ao `target_url`.

O que o R11 fecha é a escolha do caminho. Sem ele, um PR podia crescer ou apagar a lista e voltar ao parecer em arquivo, contra a E3 da ADR 0019. Com ele, crescer ou apagar reprova com a marca `NAO_LIBERAVEL` (`:1384`). Essa marca põe a violação em `custo` (`:2788`), e assim nem o rótulo, nem o PR mesclado, nem a espera a liberam. A dispensa do dia a dia só retira a `msg_protegido` dos arquivos de `DIA_A_DIA` (`:1522`), não esta. O PR também não troca a regra que o julga, porque o CI roda o script da base.

## L1 a L11 atendidos
Os 12 testes da classe `ListaFechadaSoDiminui` passaram aqui (12 OK) e passaram no CI:
- L1: `test_e3_lista_que_cresce_reprova` e `test_e3_rotulo_nao_cala` (este pelo `main`, com rótulo da dona depois do push e `[afrouxa-regra: R-CONFORMIDADE]`: rc 1);
- L2: `test_e3_lista_apagada_reprova`;
- L3: `test_e3_apaga_e_recria_maior_reprova` (diff líquido `M`);
- L4: `test_e3_lista_renomeada_reprova`;
- L5: `test_e3_lista_link_ou_pasta_reprova` (link, pasta e submódulo, lidos por `ls-tree` sem seguir link);
- L6: `test_e3_lista_modo_muda_reprova`;
- L7: `test_e3_lista_fora_da_forma_reprova` (as 10 formas, texto que não é UTF-8, falha do `cat-file` como falha do git e base fora da forma);
- L8: `test_e3_lista_reordenada_passa`;
- L9: `test_e3_merge_devolve_numero_reprova` (o L9 e as quatro variações de só L_m ou só L_h);
- L10: `test_e3_lista_criada_passa` (a parte do R14' fica no corte dele);
- L11: `test_e3_lista_que_diminui_passa`.

As specs de mutantes cobrem os mínimos do AR-1 para o R11: ⊆ trocado por ⊇ em L_m e em L_h, `100755` aceito, leitura da base trocada pela do head, `isinstance` (que deixa passar `bool`) e as guardas de ausência.

Sondas extras (scratchpad, repositório falso, sem rede), todas no resultado esperado:
- `.github` trocado por link para uma pasta com a lista maior: reprova;
- inteiro de 5000 dígitos: reprova (forma);
- mesmo conjunto com espaços e quebras: passa;
- `[-0, 1]` sobre `[1, 2]`: reprova (o 0 é número novo);
- `1E0`: reprova (forma).

## Achados
- A1 (recomendado) tests/catraca.py:1374 · não explorável: só a dona, com rótulo, cria a lista; só há autobloqueio, sem ganho. A criação (base sem lista) passa sem conferir a forma de L_m e L_h. Lista criada como [1.0] ou 100755 trava todo PR seguinte, sem rótulo que libere. Antes do PR da virada, conferir a forma também na criação.

## Sondas

## Detalhe dos achados
**A1**
- Evidência: `tests/catraca.py:1374-1375` retorna `[]` com a base sem lista, antes de ler L_m e L_h.
- Sonda (scratchpad): a criação com `[1.0]`, e também com `[1]` em `100755`, passa. Depois, o PR seguinte que nem toca a lista reprova, e o PR que a conserta para `[]` em `100644` também reprova, porque a base está fora da forma.
- Por que trava: a violação leva `NAO_LIBERAVEL` e entra em todo PR. Um PR que corrija a catraca é julgado pelo script da base, então reprova também. A saída fica só no contorno do ruleset pelo administrador.
- Caminho e severidade: não há atacante com ganho. Criar a lista exige o rótulo da dona num caminho de `PROTEGIDOS`, e o efeito é parar o portão da develop (disponibilidade). Severidade baixa. Fica fora das dimensões L1 a L11 e vira dimensão nova da matriz: a forma na criação.
- Correção mínima: com a base sem lista, ler mesmo assim L_m e L_h por `lista_fechada_em`. Ausente passa, e fora da forma reprova pelo `ValueError` que já existe. Teste: criar com `[1.0]` e com `100755` reprova.
- Esforço P. Dono: `tech-lead`. Prazo: antes do PR que cria a lista, porque a develop ainda não a tem e o risco nasce na virada.

Recomendação anterior que segue aberta, sem mudança: R2 do modelo de ameaças (seção 3), o detector `push` da develop para L_m ⊆ L_b. Dono `devops-engineer`, em cartão próprio.

## Riscos aceitos e ferramentas
Sem risco aceito. Rodei aqui os 12 testes novos e as sondas no scratchpad. O `forge-mutante` da spec não rodou: o semáforo da máquina recusou, com carga acima do teto (load1/nproc 1,00). Valem a spec lida e o CI do head. Não rodei a suíte inteira aqui (ordem do dono): vale o CI do head. As ferramentas de segredos e de workflow da skill não entram neste diff, que não tem workflow nem segredo.
