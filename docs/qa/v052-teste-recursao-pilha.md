---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-teste-recursao-pilha
commit: 738dbf38723e2cc74d7a0bfbf5766913cead474e
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-25
---
# QA: v052, JSON fundo sem depender da pilha da máquina (PR 1766, E900.229)

Aprovado, sem achado. O diff de código é o teste `tests/test_forge_copia_deps.py` (+14 -6) e o fragmento em `changelog.d/`; `bin/` não muda.

- ci: 738dbf38723e2cc74d7a0bfbf5766913cead474e verde

Lido nos check-runs do próprio sha: todos concluídos, com sucesso ou pulados por serem de push na develop.

afrouxamento real: não. Nenhum caso saiu e nenhum teste passou a ser pulado. A asserção do manifesto fundo agora aceita dois motivos, os dois de recusa, e a prova do ramo do RecursionError passou a ser um caso próprio, que não depende da pilha.

## Critério → teste → resultado

`SEL` = `Selar.test_registro_e_manifesto_grandes_ou_aninhados_recusam`; `LIM` = `LimpaEspera.test_recusada_pelo_conteudo_sai`.

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Passa com a pilha de 8 MiB e sem limite | SEL, LIM | pilha da máquina | passou |
| Sem o RecursionError no `except`, o teste cai nas duas pilhas | cópia descartável | erro que não vira recusa | caiu |
| Nenhum caso nem recusa some em relação à develop | leitura do diff | manifesto e registro fundos ou grandes | passou |
| Sem instabilidade | SEL, LIM repetidos | repetição | passou |

## Cenários e resultado real

Python 3.14.4, 4 CPUs.

1. **Duas pilhas:** `ulimit -s 8192` e `ulimit -s unlimited`, SEL e LIM: 2 de 2 verdes em cada.
2. **Vermelho antes do verde:** os mesmos dois testes na árvore da base (`443b87dba8160bada7bd6c38e47fce9a1f75950b`): verdes com 8 MiB; sem limite caem os 2 (`failures=2`), porque a recusa sai como "o manifesto.json não bate com a pasta da espera" e os testes exigiam RecursionError. No head, os 2 passam. `forge-testes --vermelho` não se aplica: o diff não tem implementação a voltar.
3. **Mutação à mão** (cópia descartável do head, `RecursionError` fora do `except` de `selar_esperas`, `bin/forge-copia:1076`):
   - 8 MiB: `FAILED (failures=6)`, caem SEL (subteste do manifesto fundo) e LIM;
   - sem limite: `FAILED (failures=5)`, cai LIM, com `RecursionError: funda` do erro injetado. SEL passa, como esperado: nessa pilha o JSON fundo é lido.
4. **Casos e asserções contra a develop:** SEL mantém as 4 entradas; LIM mantém as 3 esperas recusadas e ganha a quarta (erro injetado). As asserções de código de saída, ausência de `Traceback`, linha de recusa, espera apagada e a boa promovida continuam. No registro e no manifesto acima do teto, a asserção é a mesma. No manifesto fundo, a exigência de `RecursionError` virou um de dois motivos.
5. **Repetição:** 6 rodadas com 8 MiB e 6 sem limite, mais uma com 4096, 16384 e 65536 KiB: todas `OK`, nenhuma instabilidade.

## Não verificado
- Python 3.12 só no CI: não há essa versão no ambiente.
- O módulo inteiro não rodou aqui (ficam os dois testes do diff); a suíte é a do CI. A contagem "2 de 150 antes, 0 depois" do PR não foi refeita.
- Sem spec de mutantes: nenhuma linha de guarda mudou no diff.
