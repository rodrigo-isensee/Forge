---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-fechar-limpar-corrida
commit: 4572465fc37bd7c46419bdcd4938849593acf77e
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-29
---
# Review de segurança: v052, limpeza do fechamento pelo .lixo (PR 1954, E900.806)

**Veredito: aprovado, com uma recomendação não explorável.** Nos casos ensaiados, o que foi escrito na cópia entre a conferência e a troca de nome não se perde, e nada fora dela é apagado nem movido.

- ci: 4572465fc37bd7c46419bdcd4938849593acf77e verde
- afrouxamento real: não. Toda conferência que existia antes continua e passa a rodar duas vezes; nenhuma saiu (motivo na seção "Afrouxamento").

## Gatilhos
Gatilhos: nenhum da lista; revisão pedida no brief, porque `bin/forge-fechar` apaga pastas de trabalho.

## Achados
- A1 (recomendado) bin/forge-fechar:1155 · não explorável: com o .lixo/ em outro sistema de arquivos, a troca de nome vira cópia e remoção; o aviso diz que a cópia fica, mas ela foi para o .lixo/. Reproduzido só na função. Correção: recusar antes se o dispositivo do .lixo/ difere do da pasta das cópias.

## Sondas

## O que foi conferido
Linhas de `bin/forge-fechar` no head revisado. "Sonda" é ensaio descartável desta revisão, em cópia fictícia; "teste" é de `tests/test_fechar_limpar_corrida.py`.

| Ponto | Evidência | Resultado | Prova |
|---|---|---|---|
| Entrada que é link | `:1164` | sai só o link; o alvo fica intacto | teste e sonda |
| Entrada trocada por link durante a conferência | `:1164` | sai só o link; o alvo e a pasta levada ficam intactos | sonda |
| `.lixo/` que é link, com ou sem alvo, ou arquivo | `:1170` | nada sai; o clone fica pendente e o alvo não é criado nem tocado | teste e sonda |
| `.lixo/` trocado por link logo antes da troca de nome | `:1170`, `:1179` | o que já estava na outra pasta fica igual | sonda |
| Nome hostil (14 formas: espaço, hífen inicial, curinga, quebra de linha, aspas, substituição de comando, `fica-` e `-ok`) | `:1155`, `:1179` | intocada sai, mudada volta ao nome; nada é executado e o vizinho fica | sonda |
| Destino já ocupado no `.lixo/` por pasta, link ou arquivo | `:1152-1157` | a troca não acontece; a entrada e o ocupante ficam | sonda |
| Nome ocupado na volta por pasta, pasta vazia, arquivo ou link | `:1183` | a cópia fica ao lado, com a hora no nome; o ocupante fica intacto | teste e sonda |
| Nome e nome com a hora ocupados | `:1183` | a cópia fica como `fica-*`, que a varredura não apaga | sonda |
| Link para fora dentro da entrada | `:1179` | sai o link; o alvo fica intacto | sonda |
| Segunda conferência | `:1177` | arquivo, commit, branch ou origin mudados: o clone volta ao nome | teste |
| Varredura ao mesmo tempo e interrupção | `:1177`, `:1183` | a não conferida volta ao nome; a conferida é terminada | teste |

## Afrouxamento
- **Clone da branch do item.** `item_preso` (`:1195`) tem as conferências de antes, na mesma ordem, e repete a da branch e a do origin. A leitura da origem que falha continua segurando o clone.
- **Entrada antiga.** `antigo_preso` (`:1256`) tem as de antes, uma a uma: tempo de mudança, repositório dentro, repositório em uso pelo fechamento, origin, branch, commit mesclado e trabalho fora da origem. O `.lixo/` ganha uma exclusão própria (`:1286`).
- **Specs de mutação.** Li as seis que mudaram. As trocas acompanham as linhas novas e soltam as mesmas guardas.
- **O mutante com troca diferente** é o do clone sem commit no HEAD, em `tests/mutantes/v048-limpeza-mp6-2.json`. A forma antiga não muda o resultado: com ela, o teste passa na develop e no head, porque outra conferência já segura esse clone. A forma nova é a que o CI mata.
- **Teste antigo.** O da remoção que falha agora exige o caminho exato da sobra. Nenhum teste saiu.
- `tests/config.json`, `docs/regras/` e `hooks/` não mudam.

## Detalhe dos achados
**A1, severidade baixa, esforço P, dono: autor do PR.** `mudar_nome` usa um comando que, entre sistemas de arquivos, copia e depois remove a origem. O número do arquivo muda, a função devolve falha e o aviso de `:1172` diz que a cópia ficou. Ela está inteira no `.lixo/`, e a varredura a devolve ao nome. O que for escrito durante essa cópia pode se perder.
- **Prova:** a função, chamada sozinha entre dois sistemas de arquivos, devolveu 1; a origem sumiu e o destino recebeu o conteúdo. O fluxo inteiro não foi ensaiado assim.
- **Por que não é explorável:** depende de como a máquina foi montada, o que só o dono dela decide, e ele já controla as cópias. O Forge não monta nada no `.lixo/`.
- **Não ensaiado:** num sistema de arquivos em camadas, a pasta que veio da imagem pode ter o mesmo efeito, e comparar o dispositivo não pega esse caso.
- O corpo do PR declara o `.lixo/` em outro sistema de arquivos como não ensaiado.

## Limites
- Testes rodados aqui, OK: `tests/test_fechar_limpar_corrida.py` (7) e `tests/test_forge_fechar.py` (73). Sondas: 12 métodos; a do `.lixo/` como link sem alvo falhou na montagem do ensaio e passou ao rodar separada.
- A suíte e a mutação são as do CI do head: verdes; só a bateria final espera os pareceres.
- Resta a janela que o PR declara: um processo já dentro da pasta pode escrever entre a segunda conferência e a remoção. Ela já existia, maior, e não é piora.
- As sondas rodaram como administrador da máquina; pasta sem permissão de escrita não foi ensaiada.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Leitura do código, testes do repositório e sondas em pasta temporária; nenhuma limpeza rodou em cópia real. Varredura de segredos local não rodou; o diff não traz credencial, por leitura.
