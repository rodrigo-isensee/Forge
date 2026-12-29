---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-parecer-atalho-do-forge
commit: ab855d0200bfb5898d3a892903dc1799d0d7e323
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-28
---
# Review de segurança: v052, E900.592 (PR 1923)

Aprovado, sem achados. O resultado gravado só dispensa a conferência quando a cópia, a sessão e o destino do comando são do Forge; nos outros casos lidos e testados, o hook refaz a conferência ou recusa.

Gatilhos: controle do Forge (`hooks/parecer.py`, arquivo protegido).

- ci: ab855d0200bfb5898d3a892903dc1799d0d7e323 verde

## Achados

## Sondas

## Respostas às perguntas
1. **Cópia e sessão.** As duas têm de ser clone do Forge, e a cópia, filha direta da área dele pelo caminho real (`hooks/parecer.py:943-944`). A casa vem da conta do processo, não do ambiente. O commit conferido e a base também não podem ser de projeto, e são lidos sem substituição de objeto (`hooks/parecer.py:950-951`).
2. **Destino.** Todo repositório citado tem de ser o Forge; sem nenhum, todos os remotos da cópia (`hooks/parecer.py:1358-1367`). Palavra, opção ou alias que o hook não lê vale como destino desconhecido, e a conferência é refeita (`hooks/parecer.py:1337-1349`).
3. **Falha de leitura.** Commit ou base que falta e git que falha na leitura da versão levam à conferência inteira (`hooks/parecer.py:950`). Remotos ilegíveis recusam, o que é mais estrito (`hooks/parecer.py:1297-1299`). Nenhuma dessas falhas leva ao atalho.
4. **Limites declarados pelo autor.** Avaliados: não exploráveis.

## Há afrouxamento real de controle?
**afrouxamento real: não.** A condição nova só se soma à anterior. O reprovado gravado segue recusando antes dela (`hooks/parecer.py:969-970`), o `gh pr create` não muda e o merge local não usa o resultado gravado. A leitura do repositório numa URL passou a ignorar a consulta e o fragmento, como o `gh`. Os testes antigos mudaram a montagem, sem perder asserção.

## Provas
- `tests/test_parecer_atalho_do_forge.py`: 27 testes, `OK`, na cópia de revisão.
- Sondas próprias do hook em casa, clone, projeto e remotos fictícios, sem rodar comando real em PR: troca de pasta por lançador, opção repetida, vazia ou agrupada, URL com caminho a mais, remoto escolhido no `gh` e configuração ilegível. Nenhuma mostrou o atalho valendo para um projeto por esses meios.
- Suíte e mutação das specs do diff: verdes no CI do commit revisado.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff, o teste novo e as sondas acima. Suíte e mutação só no CI.
