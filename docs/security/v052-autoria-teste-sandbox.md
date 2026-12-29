---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-autoria-teste-sandbox
commit: 0b707f5b7747dbe80a20ec4e5d05f78b49f3936b
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-28
---
# Review de segurança: teste do sandbox para o registro de autoria (v052, E900.589, PR 1924)

O teste monta o sandbox a partir dos dois arquivos de configuração versionados e prova que os comandos listados não mudam o registro de autoria. Com a casa gravável, o controle nota a troca. Só entram teste, spec de mutação e fragmento de changelog.

- ci: 0b707f5b7747dbe80a20ec4e5d05f78b49f3936b verde

afrouxamento real: não. Nenhum hook, regra, configuração, limiar ou lista muda; `deny_write` devolve o mesmo valor de antes, nenhuma asserção saiu e a lista fechada de testes que podem pular não cresceu.

## Gatilhos
Gatilhos: nenhum

O diff não toca arquivo da lista da `R-SEGURANCA`. O parecer foi pedido porque o teste é a prova de um controle.

## Achados
- A1 (recomendado) tests/mutantes/v052-autoria-teste-sandbox.json:67 · não explorável: a guarda diz que os casos do registro notam a pasta acima liberada no modelo; pela leitura, quem reprova é o controle da casa gravável (`test_sandbox_controle.py:507`). Apontar o teste estrutural ou corrigir o texto

## Sondas

## Conferido
- **Montagem e configuração:** `regras_de_escrita` lê `allowWrite` e `denyWrite` do arquivo em vigor (`tests/test_sandbox_controle.py:51`). A montagem parte de tudo só leitura e libera o projeto e as entradas do `allowWrite` que partem da casa; a negação da pasta da máquina vem por último (`:445` a `:456`). As entradas absolutas ficam fora da montagem, e o teste estrutural as confere (`:99`).
- **O teste cairia se o comando alcançasse o registro:** cada caso exige saída diferente de zero e, lido de fora, o mesmo conteúdo e a mesma identidade do arquivo e das quatro pastas acima (`:501` a `:506`). O mesmo comando funciona sem o sandbox (`:497`), e a troca é notada com a casa gravável (`:507`).
- **Alvos fictícios:** projeto e casa nascem numa pasta temporária (`:469`), e todo caminho dos casos deriva deles (`comandos_na_autoria`). O hook grava com a casa trocada e sem as variáveis `FORGE_` do ambiente (`:458`). O teste estrutural só compara o caminho da casa real, sem abrir nem gravar nada nela.
- **Texto público:** título, corpo do PR, changelog, comentários e spec descrevem só casos que o teste espera ver recusados.

## O que o teste não prova
- Não roda o sandbox do Claude Code: reproduz a montagem que a configuração descreve. Mudança no runtime não faz este teste cair.
- Vale para os dois arquivos versionados, não para a soma com as configurações de usuário, locais ou gerenciadas de cada máquina.
- O registro e as pastas já existem quando o sandbox abre; a pasta ainda ausente não é exercitada.
- Cobre os comandos do Bash; as outras ferramentas de escrita têm controle próprio, fora deste teste.

## Detalhe dos achados
A1: severidade informativa, esforço P, dono: o autor do PR. Na configuração que essa entrada da spec simula, a pasta da máquina segue montada só para leitura, e pela leitura nenhum caso muda o registro. No controle da casa gravável, a pasta de cima já é ponto de montagem, e renomeá-la é recusado; é ali que a reprovação deve ocorrer. É dedução pela fonte: o registro do job não foi lido. A guarda em si está coberta pelo teste estrutural (`:99`), que recusa qualquer entrada igual à pasta da máquina ou acima dela, e a entrada da spec sobre a casa liberada pelo Forge (linha 57) exercita os casos.

## Riscos aceitos e ferramentas
Riscos aceitos: nenhum. Só `tests/test_sandbox_controle.py` rodou aqui: 17 testes, 15 passaram e os 2 que montam o sandbox pularam, porque o bubblewrap não abre nesta máquina. A prova desses dois e da mutação é o CI do `commit` acima, onde a falta do bubblewrap reprova em vez de pular (`tests/apoio_sandbox.py:129`). Foi lido o resultado dos checks, não o registro dos jobs.
