---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-mutante-id-repetido
commit: a034beab9fa51a05785643c90749d508507ff5d4
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-07
---
# Review: v049 (PR 1303, forge-mutante --conferir acusa id de mutante repetido no pedido, E1.884)

Primeira rodada, diff inteiro contra a `develop` (Base-sha 8ab7c6e9) no head a034beab: código só em `bin/forge-mutante` (+29/-1, `ids_repetidos` e a chamada em `conferir`, mais o texto de ajuda), dentro do teto H1, um comportamento só; o resto é teste (`tests/test_forge_mutante.py`, `tests/test_forge_abrir_pr.py`), spec de mutante e fragmento.

- ci: a034beab9fa51a05785643c90749d508507ff5d4 verde
- run CI do head `completed success`; `gh pr checks 1303` todo `pass`, pendente só `bateria (espera parecer)`; o run antigo da Catraca com `failure` no mesmo SHA foi sucedido por outro `success`

## O que conferi
- Requisito da E1.884: `--conferir` com `--todas`, com `--base` e na árvore acusa `<spec>: id de mutante repetido: <id> (também em <outra spec>)` com rc 1 entre specs do mesmo pedido (`pedido_da_spec`, a mesma regra da rodada, então a spec dividida `x-2.json` conta como `x`); no `--base`, as specs do rev (ou da árvore, sem `--rev`) fora do diff entram só na comparação, e a ilegível ou inválida sai dela (`except ValueError` e `if not validar_spec`), sem barrar; spec inválida do diff segue rc 2 antes da comparação; pedidos diferentes e ids que só diferem na caixa não acusam; sem repetição a saída fica igual. Cada ponto tem teste em `ConferirIdRepetido`.
- `ler_no_commit` só levanta `ValueError` e `fonte` também; o `except ValueError` em `bin/forge-mutante:915` cobre a spec fora do diff ilegível, grande demais ou fora do UTF-8. JSON que não é objeto cai em `validar_spec` (fecha na dúvida), sem `KeyError` adiante. A chave de `donos` sempre existe para a spec conferida, que está em `todas`.
- `tests/test_forge_abrir_pr.py` (fora da linha de arquivos do brief): `ArquivosDoBrief.commitar` copiava `x.json` (pedido `x`, um id só) para `tests/mutantes/x-2.json`, que agora é repetição real no pedido `x`, e o `forge-abrir-pr` chama `--conferir --base`. A troca dá id próprio a cada cópia, sem mexer em nenhuma asserção dos 8 testes da classe: efeito necessário, não esconde teste.
- Guardas do diff (`bin/forge-mutante:915`, `:917`, `:925`, `:954`, `:955`): uma por linha em `tests/mutantes/v049-mutante-id-repetido.json`, cada uma com teste de comportamento do ramo de falha.
- Riscos do PR lidos: `--conferir --todas` já saía rc 1 no Forge pelas pendentes, e o teste AR-12 filtra só as linhas `o trecho aparece`; o custo do `--base` (de cerca de 0,5 s para 5 s) fica no recomendado abaixo.
- Rodei à mão, um por vez, `FORGE_SUITE_PROCS=1`: `tests.test_forge_mutante.ConferirIdRepetido` (10 OK), `tests.test_forge_abrir_pr.ArquivosDoBrief` (8 OK) e `bin/forge-mutante tests/mutantes/v049-mutante-id-repetido.json --base 8ab7c6e9`: os 5 mutantes morreram (linhas 915, 917, 925, 954, 955), rc 0.
- Commits: dois, Conventional Commits em português, o conserto e o ajuste do teste vizinho separados; fragmento em `changelog.d/`, sem tocar o `CHANGELOG.md` nem a versão.

## Achados
- A1 (recomendado) bin/forge-mutante:914 · cada spec fora do diff é lida por um `git show` próprio (o PR mede de 0,5 s para 5 s no Forge); um `git cat-file --batch` único lê todas de uma vez e devolve o `--conferir --base` a menos de 1 s.

## Sondas

## Parecer
Aprovado no head a034beab. Faz o que a E1.884 pede, nem mais nem menos; o teste vizinho mudou por efeito necessário, sem afrouxar asserção; CI do head verde. O único achado é de custo e vira cartão depois do merge. Lembrete do brief: o PR só entra na `develop` depois da promoção da 0.49.2.
