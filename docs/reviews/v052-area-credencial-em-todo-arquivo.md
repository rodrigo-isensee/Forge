---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-area-credencial-em-todo-arquivo
commit: 595dc102b1d1555c825a661269e531a390c9e0e2
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-24
---
# Review: v052, E900.65 (PR 1739)

- ci: 595dc102b1d1555c825a661269e531a390c9e0e2 verde

## Achados
- A2 (recomendado) bin/forge-check:7515 · segue da 1.ª rodada: a busca roda antes da conferência de tipo e tamanho. Adiado por decisão técnica (E900.59) para o item seguinte da área; não impede este PR.

## Sondas
- S1 · cabeçalho de `docs/diz "oi" aqui.md` com e sem o `strip` de bin/forge-check:7473 · espera: avisos diferentes · obtido: diferentes; sem o `strip` sobram a aspa de fora e o `b/`
- S2 · o mesmo cabeçalho com o `strip` só da aspa, sem o `\t` · espera: aviso diferente do atual · obtido: diferente; sobra a aspa do fim

## Parecer
Aprovado. Segunda rodada: o bloqueante da primeira está resolvido e o delta não traz defeito novo.

**A1: resolvido.** O teste `test_credencial_em_arquivo_que_o_git_poe_entre_aspas` usa um nome com aspas e espaço, e exige o aviso sem a aspa de fora e sem o `b/`. Os dois mutantes do nome (sem o `strip`, e com o `strip` só da aspa) apontam para ele, e as sondas S1 e S2 confirmam que cada um muda o aviso. O job de mutação da segunda spec, vermelho na primeira rodada, está verde. O comentário de bin/forge-check:7473 agora cita as aspas e o `\t`.

**A2: aberto, adiado.** Era recomendado e segue recomendado. O corte está registrado no pedido (E900.59).

**Delta lido.** De 4248819eb a 595dc102b: o comentário em bin/forge-check:7473 (nenhuma instrução mudou), a segunda spec de mutantes, o teste novo e o parâmetro `impresso` do auxiliar `acusa`. O parâmetro só vale quando informado; os testes anteriores seguem exigindo o nome do disco.

**Limite cosmético, sem achado.** No nome que termina em aspas, o aviso perde essa aspa final (`fim"` sai como `fim\`). A credencial é acusada com a linha certa, e o arquivo segue reconhecível.

**Leitura por estado.** O código não mudou desde a primeira rodada, em que ela acertou com vários arquivos, arquivo novo, vazio, renomeado, apagado e só mudança de modo. Nesta, oito arquivos no mesmo preparado, com aspas, tabulação e barra invertida no nome, foram todos acusados com a linha certa e sem o valor no aviso.

**Isenção da condição antiga.** Verdadeira: o papel de `l.startswith("+++ b/")` passou ao ramo do cabeçalho, com mutantes próprios na primeira spec.

**Mudanças além da receita.** Cabem no mesmo comportamento: ler em bytes, não citar o nome acentuado e recusar na falha servem à mesma busca e ao mesmo aviso.

**Afrouxamento real: não.** A busca lê mais conteúdo, e a falha de leitura, que valia por busca sem achado, passa a recusar. Nada que era recusado passa a ser aceito.

**Testes.** `python3 -m unittest tests.test_area_git_neutro`: 16 verdes nesta cópia. `forge-mutante --cobertura` contra a base: cinco condições cobertas, uma isenta, nenhuma descoberta. Os mutantes não rodaram aqui; vale o job do CI.

**CI.** No commit revisado, estão verdes as dez partes da suíte, as duas specs de mutação, a instalação e as verificações longas. A `catraca` vermelha é de uma rodada substituída: a conferência mais nova do mesmo head está verde e só espera o rótulo.
