---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-conferir-spec-do-arquivo
commit: f883757d41d1a44f206074b9e8bb32d1df988709
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-23
---
# Review: v049 (E1.3453, PR 1678, E1.3447)

- ci: f883757d41d1a44f206074b9e8bb32d1df988709 verde

Run 51364505665 no head revisado, concluído com sucesso: suíte 10/10, mutação das quatro specs do diff, instalação e catraca. Depois dele a branch só ganhou o parecer de segurança.

## Origem deste parecer
Houve um parecer anterior, de outra instância do tech-lead, que não chegou a ser publicado por causa do origin da cópia dela. Este foi feito de novo: li o diff, o código e os testes antes de abrir aquele texto; as sondas e as medições abaixo rodei depois de tê-lo lido. O veredito coincide. Os dois achados dele (A1 e A2 abaixo) foram conferidos por mim na fonte; o A3 é das minhas medições. O que ele afirma e eu não reproduzi não entrou aqui.

## Escopo conferido
Diff inteiro de `4a1ecb57..f883757d`: um commit, 7 arquivos, `bin/forge-mutante` +34 −5, um comportamento só. O revisor não é o autor.
- `bin/forge-mutante:1311` (`specs_do_arquivo`): o diff parte do merge-base e vai até o commit ou até a árvore, conforme o modo; `--no-renames` faz o arquivo movido contar pelo nome velho. Com só specs no diff, não lê as alheias.
- `bin/forge-mutante:1385`: a lista nova só se soma à do diff; nenhuma spec antes conferida sai.
- `bin/forge-mutante:1404`: antes, a spec fora do diff só podia vir do trecho do dono; por isso a condição mais curta dá o mesmo resultado para ela e também cobre a que entra pelo arquivo tocado.
- `bin/forge-mutante:1410`: o id repetido segue conferido nas specs do diff, nas do trecho e no `--todas`.
- `bin/forge-abrir-pr:70` usa este modo e passa a parar na spec envelhecida antes do PR, que é o objetivo da etapa.

## Os dois testes que mudaram de sentido
Só caiu o silêncio que a etapa remove; nenhuma garantia se perdeu.
- `test_spec_da_base_fora_do_diff_fica_fora_tambem_na_arvore`: o cenário antigo (o diff reescreve a linha vigiada e a saída é 0) é o próprio defeito, e agora é cobrado com saída 1 no teste do primeiro ataque. A garantia da I-074 fica: a árvore não transforma toda spec em spec do diff. O teste a cobra com uma spec já velha de arquivo não tocado, e agora também com `--rev HEAD`.
- `test_spec_de_arquivo_que_o_trecho_nao_toca_fica_fora_do_base`: a base passou para depois do envelhecimento. O trecho continua sem tocar o arquivo da spec velha, e ela continua fora. Com a base nova o diff do teste fica vazio; o caso com diff não vazio está no teste acima.
- As guardas antigas que citam esses testes (`tests/mutantes/v049-mutante-arvore.json:30` e `tests/mutantes/v049-mutante-ancora-trecho-do-dono-2.json:10`) ainda seriam derrubadas: nos dois casos a spec velha entraria e a saída seria 1. Isto é leitura; o CI deste PR não rodou essas duas specs.

## O realinhamento das duas specs antigas
Mesma guarda e mesmo teste nas duas; nenhum mutante saiu.
- `tests/mutantes/v047-specs-conferidas.json:39`: a troca segue sendo `todas` por `False` na escolha das isentas.
- `tests/mutantes/v049-mutante-ancora-trecho-do-dono.json:79`: só o `de` mudou; o `para` é o mesmo.
- O CI rodou as duas no head, verdes.
- A ampliação do escopo (brief 1739) era necessária: o texto antigo aparece 1 vez na fonte da base e 0 na do head, então o `--conferir --todas` da suíte reprovaria (AR-12).

## Afrouxamento real
Não. A conferência ganha specs, e o silêncio vira saída 1 ou 2. `docs/regras/` e `tests/config.json` não mudam.

## Testes e sondas do revisor
- Classes `Conferir`, `ConferirTrechoDoDono` e `ConferirIdRepetido`: 38 testes, OK.
- Ferramenta da base contra a do head, em repositório descartável: trecho reescrito, 0 e 1; arquivo movido de pasta, 0 e 1; chamada de subpasta com a árvore suja, 0 e 1; spec alheia fora do UTF-8, 0 e 2, com o nome; só o modo do arquivo mudado, 0 e 0.
- `--conferir --todas` neste repositório: a saída das duas versões é idêntica, byte a byte.
- `--conferir --base 4a1ecb57 --rev HEAD` neste PR: saída 0.

## Achados
- A1 (recomendado) bin/forge-mutante:1372 · A docstring de `conferir` ganhou uma linha de 184 caracteres, fora da quebra do bloco, e a 1373 ainda diz que 0 é "nenhuma spec no diff". Quebrar a linha e usar "sem nada a conferir", como no cabeçalho.
- A2 (recomendado) bin/forge-mutante:1416 · O sucesso do `--base` ainda diz "o trecho de cada spec do diff está no lugar", mas a conferência inclui specs fora do diff. Citar também as do arquivo tocado.
- A3 (recomendado) bin/forge-mutante:1311 · Com `--rev HEAD`, o modo do forge-abrir-pr, cada spec é lida por um `git show` aqui e de novo em `ids_repetidos`: 21 s na base e 42 s no head, máquina carregada; o PR só cita 1,7 s, da árvore. Guardar a primeira leitura.

## Sondas

## Parecer
Aprovado. O código faz o que a etapa pede, com uma função pequena, e as guardas novas têm mutante declarado e verde no CI. O A3 é o mesmo ponto do A4 da segurança, medido em separado; fica longe do corte de 300 s do `forge-abrir-pr` e não devolve a entrega. A1 e A2 são de texto.
