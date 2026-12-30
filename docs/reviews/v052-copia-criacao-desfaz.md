---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-copia-criacao-desfaz
commit: d3215c50fef5415bbdcff381852c8278fc06a691
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-30
---
# Review: v052, etapa E900.1169 (PR 2010, volta 1)

Delta lido, por `forge-check parecer delta`: de `f92448a1b3702a8e2f3b6e230c7290e0af70d17c` a `d3215c50fef5415bbdcff381852c8278fc06a691`, 5 arquivos (`bin/forge-copia`, as três specs de mutantes do pedido e `tests/test_copia_criacao_desfaz.py`). O parecer anterior, reprovado, está no commit `084ae95ce`.

## Achados
- A3 (recomendado) bin/forge-copia:379 · continua do parecer anterior e não barra: destino com pastas intermediárias que não existiam; a parada tira só a última, e as de cima ficam, vazias. O corpo do PR agora declara isso.

## Parecer
Aprovado. Os dois bloqueantes do parecer anterior fecharam, e o delta não trouxe outro.

afrouxamento real: não. Nenhuma recusa nem conferência existente ficou mais fraca. O delta só estreita o que o desfazer pode apagar e acrescenta um aviso.

**A1 (registro de outra criação): fechado.** Um registro só conta como desta chamada se é novo, aponta para a pasta, está na branch que ela criou e a pasta foi aberta e travada por ela. Na worktree, o conteúdo só sai com esse registro. Repeti as três corridas de antes da trava (outra criação pela ferramenta, a mesma com SIGTERM na primeira e outra pelo `git worktree add`): a segunda cópia fica inteira, com `git status` em 0 e o registro no lugar. A quarta, com a pasta já travada, agora é teste do PR e passa.

**A2 (descritor 0): fechado.** `clone` e `worktree` com a entrada padrão fechada saem 0, e a parada nesse estado também se desfaz.

**Os testes novos provam o conserto.** As classes `DuasNoMesmoDestino` e `EntradaFechada` passam neste head; com o `bin/forge-copia` de `f92448a1b`, 7 dos 8 testes falham. O oitavo cobre a worktree de outro lugar na mesma branch, que já ficava antes.

**As 155 linhas.** Justificam-se. São 145 adições e 10 remoções em `bin/forge-copia`, 5 acima do teto, com a linha `teto:` no PR. As guardas da volta são do mesmo desfazer, cada uma com teste e mutante, e a mutação das três specs está verde no CI: tirar uma deixa a suíte vermelha.

**Os três limites do corpo.** Justificam-se; nenhum tem prova de autoria barata.
- `clone` parado com outro programa gravando na pasta já aberta: não há registro que separe os autores. Aceito por leitura.
- Worktree de outro na branch desta chamada e no mesmo destino: reproduzi, e a worktree do outro sai. Exige que ele use, sem a ferramenta, a branch criada instantes antes e a mesma pasta; pela ferramenta, a branch que já existe é recusada.
- Parada entre a pasta gravada e o `HEAD` do registro: fica tudo, com aviso. Erra para o lado seguro. O mesmo vale se o `HEAD` da worktree sai da branch durante a instalação: reproduzi, nada é apagado e o aviso diz.

**Develop de hoje.** Trazer `7c396915357fe4fa278d5a9c1d63d08b3e13b456` não dá conflito (`git merge-tree`).

**Provas**
- `python3 -m unittest -q tests.test_copia_criacao_desfaz`: 36 testes, OK.
- Sondas em pasta temporária, com o código deste head: as do parecer anterior e três novas (branch e destino iguais, `HEAD` solto na instalação, registro com caminho relativo, que se desfaz inteiro).
- CI deste head: suíte, instalação, mutação das specs do diff e catraca verdes; pendente só a bateria, que espera o parecer.
- Não rodado aqui: a suíte inteira e a mutação; valem as do CI.

- ci: d3215c50fef5415bbdcff381852c8278fc06a691 verde
