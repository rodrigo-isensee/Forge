---
tipo: review
contrato: 1
pedido: release-0.51.1
branch: melhoria/release-0.51.1
commit: be6c4a0480fb10ed7af41774134a60caabc7d30c
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-29
---
# Review: leva da 0.51.1 contra a main (release-0.51.1 E2.1)

Lido o diff de `bin/`, `hooks/`, `scripts/`, `agents/`, `skills/`, `templates/` e `tests/catraca.py` de origin/main (78345b8ff3bdad8e233e17867d6853b8a7892afb) até o `commit:`, a marca, o corpo do PR 1933 e os testes que a catraca aponta. Cada PR já tem parecer próprio; aqui se julga o conjunto.

## Achados
- A1 (recomendado) hooks/salvar.py:35 · Pela leitura, quem voltar à 0.51.0 perde o salvamento automático nas cópias criadas pela 0.51.1: a lista antiga não aceita o `core.hooksPath` que a cópia nova grava (#1944). O trabalho segue no disco. O corpo não avisa; dizer isso no PR da main.
- A2 (recomendado) bin/forge-copia:2199 · A sobra pela metade que a 0.51.0 deixou no `.lixo` volta ao nome e fica listada até sair à mão (#1921, ensaiado no parecer de segurança dele). Nada se perde. O "Para quem atualiza" só fala da remoção interrompida em geral; acrescentar o caso.

## Parecer
Aprovado. Nenhum bloqueante: não achei, no conjunto, nada que quebre quem atualiza ou perca dado.

### Como os PRs se juntam
- **Cópia nova com hooks (#1944) e limpeza (#1921):** a limpeza já aceitava `core.hooksPath` só com o valor exato `.githooks`, o que a cópia nova grava, e todo git dela anula os hooks. A cópia nova segue apagável. O salvamento automático aceita o mesmo par exato.
- **União de blocos (#1903, #1914, #1926):** a árvore se une à `base` e depois ao principal; as dependências, ao principal e depois à cópia irmã. As duas usam a mesma função, que compara antes de unir, e os tetos somam as fontes. O código de saída não muda.
- **Remoções (#1921, #1938):** áreas separadas, a das cópias e a das esperas de dependências. Nas duas, o nome muda antes de apagar, e o que foi interrompido não passa por inteiro.
- **Rede e publicação (#1902, #1910):** a busca do head que falta usa a leitura de rede do #1902. O head aceito é o que o `gh` devolveu, com a mesma conferência commit a commit; a busca que falha recusa.
- **Hook `conformidade` (#1904, #1922):** trechos separados. Um alarga o que conta como a ferramenta de abrir PR; o outro tira a condição que estreitava a recusa por prazo.
- **Catraca (#1897, #1915, #1935):** uma regra nova que só recusa e uma lista de protegidos que só cresce. O #1935 passa a proteger o `bin/forge-mutante`, que o #1911 muda; por isso a catraca desta versão o acusa e a da main não.
- **Fechamento, abertura e medidas (#1906, #1913, #1911, #1918, #1919, #1929):** cada um num trecho próprio. Nenhum troca um código de saída de recusa por sucesso.
- **Sem leitor ainda (#1907, #1915):** `hooks/_autoria.py` não é importado por nada em `bin/`, `hooks/` ou `scripts/`, e a prova de versão da máquina só é relida por quem a grava. O corpo diz isso.

### Marca e CHANGELOG
- Contra a develop em 3d2de63173ae840e8ab0d4c57adb44b810a2b003 mudam só o `CHANGELOG.md`, as duas `plugin.json` e os 34 fragmentos apagados. Nenhuma linha de código.
- Comparado por script: 34 fragmentos, 35 entradas, 35 na seção 0.51.1. São 24 idênticas e 11 com texto acertado, as mesmas 11 que o corpo lista. O resto do `CHANGELOG.md` é igual.
- As entradas de código, lidas contra o diff, dizem só o que foi entregue, inclusive as 11 acertadas. As de teste e de texto foram conferidas pelos arquivos do diff e pelos pareceres de cada PR.

### Corpo do PR 1933
- Os 34 PRs do corpo são os 34 merges do git desde a marca da 0.51.0. Os rótulos citados conferem com os do GitHub.
- As 774 linhas do `teto:` conferem, somadas de `bin/`, `hooks/`, `scripts/` e `tests/catraca.py`.
- A exceção `R-QA` do #1904 está declarada certo: o que é, por que a catraca a acusa, que a autorização vale só para aquele PR e que a promoção e a main ainda esperam a palavra do dono. Aqui ela não conta como aceita nem como falta, e não trava a marca.

## Regras afrouxadas da versão
- afrouxamento real: não. Nenhum dos 34 PRs enfraquece recusa, trava, limite ou asserção que protegia alguma coisa; os 102 pareceres da leva dizem o mesmo, e a leitura do conjunto não achou soma de mudanças que afrouxe.

| PR | O que é | Afrouxa? | Ordem do dono | Rótulo no PR | Confere com o diff |
|---|---|---|---|---|---|
| #1904 | exceção `R-QA` declarada no título: duas comparações por caractere apagadas em `hooks/conformidade.py`, trocadas pela biblioteca padrão, sem mutante possível para a condição que saiu | não | só para o título desse PR (28/12/2026); homolog e main esperam a palavra dele | sim | sim: a catraca acusa só essas duas condições |

**Com rótulo e sem afrouxar:** #1897, #1902, #1903, #1904, #1910 e #1922.

**Sem rótulo, em arquivo que a catraca protege:** #1915 e #1935 só acrescentam itens à lista de protegidos. O #1911 mudou o `bin/forge-mutante` antes de ele entrar na lista, e só a linha impressa.

**Pontos que parecem afrouxar e não afrouxam:** #1908 (o prazo de 300 s é folga contra travamento), #1921 (o que não é pasta deixa de contar como falha, mas nada dele é apagado), #1944 (só o par exato, que o git do salvamento anula) e #1945 (o atraso simulado cai, com a mesma recusa e o mesmo corte).

### O que a catraca acusa contra a main
`tests/catraca.py --modo regras --base origin/main` no `commit:`, rodada aqui com a catraca desta versão: rc 1, oito violações, as que o corpo descreve. Por isso o PR para a homolog e o da main precisam do rótulo do dono.
- `R-QA`, duas condições de `hooks/conformidade.py` em uma violação: #1904.
- `R-CONFORMIDADE`, sete arquivos: `bin/forge-check` (#1910), `bin/forge_pareceres.py` (#1902), `hooks/_comum.py` (#1922), `hooks/conformidade.py` (#1904), `tests/catraca.py` (#1897, #1915 e #1935), `hooks/_autoria.py` (#1915) e `bin/forge-mutante` (#1911).

As seis da catraca da main são essas menos as duas últimas, pela diferença das listas de protegidos; a da main não foi rodada aqui.

### Os cinco testes com valor esperado trocado
São os que a catraca aponta e os que o corpo lista. Todos com motivo, e a proteção segue exigida em cada um:
- #1910 (1), `test_publicar_clone_com_origin_forjado_recusa`: segue recusando com código 1 e sem publicar; o texto agora diz que o head não está na cópia.
- #1921 (2), `test_sobra_do_lixo_em_uso_espera` e `test_a9_lixo_antigo_e_terminado_e_nao_conta_como_copia`: a sobra do teste ganha a marca de conferida no nome; esperar a que está em uso, terminar a conferida e não seguir link continuam exigidos.
- #1938 (1), `test_vencida_que_nao_sai_guarda_a_vista`: a espera que não saiu fica com o nome `apagando-`, e o teste passa a exigir que a rodada seguinte a recolha.
- #1939 (1), `test_corpus_da_plataforma_o_fechado_sem_merge_so_vem_pela_lista_da_branch`: comparava literais entre si; agora os entrega ao `gh` falso, roda o script e exige a recusa e o merge.

### Testes e CI
- ci: be6c4a0480fb10ed7af41774134a60caabc7d30c verde
  Run 52481836758: suíte 10/10, instalação, mutação, passos e verificações longas em pass; catraca contra a develop em pass (run 52481878843). Só a `bateria` espera o parecer.
- Os 102 pareceres que a leva traz (review, QA e segurança dos 34 PRs) estão aprovados, e nenhum tem achado bloqueante em aberto.
- Não verificado: suíte e mutação à mão (máquina carregada), a catraca da main, sondas à mão do conjunto (o A1 vem da leitura), e `forge atualizar` e `forge voltar-versao` de ponta a ponta.
