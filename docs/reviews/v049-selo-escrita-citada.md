---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-selo-escrita-citada
commit: 2a068b9fd84ed0b8464e346517b786d7426f0a16
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-15
---
# Review: v049 (PR 1536, selo não barra o que está só citado no brief de volta, E1.2383; review E1.2406)

Base `92464bcc7ec2`, diff de 2 commits (a correção e o refactor que leva a citação ao conjunto das conferidas sem mudar a chamada de `conferir_escrita`). Escopo completo.

## O que foi lido
- `bin/forge-check`: `citacoes_do_brief_de_volta` (19 linhas) e a linha nova em `conferir_brief`; `caminhos_do_entregar`, `sem_entrada_de_sonda` e `sem_texto_de_achado` sem mudança, relidos para o efeito.
- `tests/test_brief_sonda_escrita.py` e `tests/test_brief_ej34_sonda.py`: os testes reescritos e a classe nova com as linhas reais do brief 1232.
- As 4 specs de `tests/mutantes/` tocadas e o fragmento do changelog.

## Afrouxamento contra o decidido
A decisão do dono de 15/12 16:32 (opção A) e a etapa E1.2383 pedem: no selo, o caminho só citado numa linha de sonda ou de achado copiada do parecer deixa de contar como escrita; `- arquivos:` e a linha comum do Entregar seguem barradas. O código faz isso e não mais:
- só no brief com `Volta-de:` (sem ele, conjunto vazio; fixado nos dois testes `sem_volta_de`);
- só a entrada da sonda e o texto do achado; a marca, o `espera:` e a decisão do recomendado (depois do último ` · `) seguem conferidos (`test_caminho_na_decisao_segue_barrado`);
- `- arquivos:`, a linha comum e a sonda fora do formato seguem com rc 1 e `escrita: barrada` (`test_arquivos_ou_linha_comum_com_pasta_de_parecer_segue_barrada`, com as linhas do 1232 presentes);
- a conferência da volta não muda: sonda sem par, parecer com problema e `--ref` que não é commit seguem reprovando, agora pela volta e não pela escrita (os testes renomeados afirmam o motivo e o rc 1).
O hook `conformidade` em tempo de escrita não é tocado; o selo é a conferência prévia. Título com `[afrouxa-regra: R-CONFORMIDADE]`, rascunho, critério de reversão e medida no corpo do PR (`R-DECISAO`).

## Testes reescritos
Cada teste que fixava "sem parecer relido segue barrado" passou a fixar o novo comportamento e, onde havia outro controle, a afirmá-lo (a mensagem da volta e o rc 1), sem só apagar a asserção. O teste que cai antes usa as linhas S1, S2 e A1 reais do brief 1232. O controle do achado já conferido com ` · ` no texto prova que a conferência pelo parecer segue valendo antes do formato. Um controle se perdeu sem substituto: ver A1.

## Mutantes
Spec nova com 7 mutantes, um por guarda e operando da função nova. Nas 3 specs antigas, as guardas da conferência pelo parecer passaram a apontar testes onde ainda têm efeito (EJ 34, citação, achado com separador). O job `mutação (specs do diff)` das 4 specs está verde no head (CI abaixo); não rerrodei.

## Verificação local
`python3 -m unittest tests.test_brief_sonda_escrita tests.test_brief_ej34_sonda`: 37 testes, OK, no head 2a068b9fd84e.

## Achados
- A1 (recomendado) bin/forge-check:10374 · o achado com texto alterado agora passa no selo e na volta (só a sonda é pareada com o parecer; `test_achado_com_texto_alterado_nao_barra_a_escrita` fixa isso). Cartão: com o parecer relido na --ref, a volta parear o texto do achado como faz com a sonda.

## Parecer
Aprovado. O afrouxamento é o decidido pelo dono e se limita à conferência de escrita do selo no brief de volta; os bloqueios reais seguem fixados por teste com rc 1, os testes reescritos afirmam o comportamento novo e a recusa que resta, e os mutantes estão realinhados e verdes no CI. A1 não bloqueia: o hook em tempo de escrita segue barrando a escrita real, e o critério de reversão do PR cobre o caso.

- ci: 2a068b9fd84ed0b8464e346517b786d7426f0a16 verde
gh pr checks 1536 no head: suíte 10/10, instalação, mutação das 4 specs, catraca (conferência) e bateria verdes; fora disso, só bateria e catraca, que esperam o parecer e o rótulo.
