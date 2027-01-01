---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-aceite-pede-rotulo
commit: b1cc3612dede3752282ed40790353e21e2c6f2db
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-31
---
# Review: v052 E900.1383, aceite de risco pede o rótulo do dono (PR 2057)

## Rodada anterior: reprovado no head `ec215b16d1370aa86f103bd01c1db004a828181e`
Reprovado por um achado só:

1. **A1, bloqueante,** `docs/regras/R-SEGURANCA.md:13`: a frase nova (130 caracteres) passa de dois tetos de texto e reprova a suíte: 2033 no arquivo (teto 1906) e 37634 no núcleo (teto 37511).

### O que faltava mudar
- Na base `ef31f9cd9` o arquivo mede 1903 e o núcleo 37504: sobram 3 e 7 caracteres. Encurtar a frase não resolve; ela precisa sair do arquivo.
- Sugestão de destino: `skills/engineering-practices/rigor-por-classe.md`, que a própria `R-SEGURANCA` já cita. O destino não foi testado.

### CI daquele head
Concluído, com duas partes da suíte vermelhas, ambas por teste reprovado e não por prazo: a 7/10 (`test_jarvis_e_regras_cabem_na_metade_da_base`) e a 9/10 (`test_nenhuma_metrica_passa_do_teto`). As duas têm a causa do A1 e foram reproduzidas na cópia de revisão. O check `bateria` estava vermelho. As outras oito partes, a instalação e a mutação das duas specs do diff estavam verdes.

### O que foi conferido naquela rodada
- **Pede o rótulo:** aceite novo, mudado ou apagado é recusado sem o rótulo, por teste. Mover também conta: `alterados` usa `--no-renames` e vê o caminho antigo e o novo (por leitura).
- **O rótulo fica preso ao texto:** o aceite trocado depois do rótulo é recusado, e o envio que não o toca mantém o rótulo.
- **Os demais documentos de segurança seguem sem pedir:** o teste do parecer comum em `docs/security/` passa sem rótulo.
- **`bin/forge-changelog`:** o corte 1 do desenho não lista esse arquivo; a linha é consequência dele, porque `test_todo_caminho_que_a_catraca_protege_e_guarda` exige que os caminhos de guarda acompanhem os da catraca.
- **O que escapou:** aquela rodada disse que o código da catraca estava certo e não precisava mudar. Não estava: a pasta trocada por link passava sem rótulo, como o QA e a segurança acharam.
- **Convivência com o PR 2055:** a junção com o head `d2a8c780b8231eea845856474d21408bea169ba6`, em cópia descartável, não teve conflito, e os testes dos dois PRs passaram nela.

## Revalidação no head `b1cc3612dede3752282ed40790353e21e2c6f2db`
Delta lido: de `ec215b16d1370aa86f103bd01c1db004a828181e` a `b1cc3612dede3752282ed40790353e21e2c6f2db`, pelo `forge-check parecer delta`, sem o que veio da `develop`. O merge da `develop` (`2751a06ab`) tem a mesma árvore do merge automático do git: nada foi mudado à mão nele.

- **A1 fechado.** `docs/regras/` está igual ao da `develop`, e os dois testes que reprovavam passam (S1 e S2). A frase saiu do PR em vez de ir para outro arquivo; basta, porque a recusa da catraca diz que o aceite de risco é controle e que só passa com o rótulo do dono.
- **Pasta trocada por link: pede o rótulo.** `toca_aceite` cobre o que está dentro da pasta e a troca dela, de `docs/security` ou de `docs`. Vale sem rótulo e com a troca feita depois dele. Nome vizinho segue sem pedir.
- **O ponto em `pareceres_do_pedido` cabe no item.** É a mesma promessa, o rótulo cai se o aceite mudar depois. O link em `docs/security/aceites` começa por `docs/security/` e contava como parecer que pode mudar; trocar o destino dele mantinha o rótulo. É uma condição trocada, com teste e mutante próprios, e só tira caminho da lista dos livres.
- **Tamanho:** 2 linhas de código pela contagem da H1 (`bin/forge-changelog`, uma a mais e uma a menos) e 8 arquivos ao todo. `tests/catraca.py` fica fora da conta e tem 12 a mais e 6 a menos.
- **Corpo e changelog dizem o que o código faz.** Os nove casos de link que o corpo diz que passavam antes foram conferidos (S3). O fragmento cita o link, a pasta acima e a queda do rótulo.
- **Defeito novo:** nenhum achado no delta.

## Sondas
- S1 · head novo: python3 -m unittest tests.test_metricas_texto · espera: OK · obtido: OK
- S2 · head novo: python3 -m unittest tests.test_jarvis_nucleo.OrcamentoDeInstrucao · espera: OK · obtido: OK
- S3 · os testes de `AceitePedeRotulo` do head novo sobre a `tests/catraca.py` de antes do conserto (`2751a06ab`) · espera: só os nove casos de link reprovam · obtido: Ran 13 tests, FAILED (failures=9), os nove de link

## Parecer
**Aprovado.** O achado está fechado, o conserto do link está certo e não há nada a mudar.

Rodados na cópia, numa chamada só: `AceitePedeRotulo`, `AtaquesAosCaminhos` e os dois testes das sondas S1 e S2, 24 testes, OK.

afrouxamento real: não. A regra passa a recusar mais casos, a lista do que prende o rótulo cresce e a dos pareceres livres diminui; nada que a `develop` recusa passa a ser aceito. O rótulo é pedido só porque o PR muda `tests/catraca.py`.

- ci: b1cc3612dede3752282ed40790353e21e2c6f2db verde

No CI do head, as dez partes da suíte, a mutação das três specs do diff, a instalação e `catraca (conferência)` estão verdes; pendentes, só os que esperam parecer e rótulo. A mutação não foi rodada na cópia: a prova é a do CI. O parecer de segurança aparece aprovado no mesmo head.
