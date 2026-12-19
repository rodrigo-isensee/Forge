---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-medir-maquina-tmp-orfao
commit: 321a4749965a0b925424dc9cfa0760b26c89cdea
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-18
---
# Review de segurança: v049 (PR 1596, medir-maquina apaga o .tmp quando a troca falha)

1.ª rodada no head 321a4749 (E1.2887), diff inteiro `573b5309..321a4749`: `hooks/medir-maquina.py` (:72-78), `tests/test_hook_medir_maquina_relogio.py` (classe `MedirMaquinaTmpOrfao`), `tests/mutantes/v049-medir-maquina-tmp.json` (3 mutantes) e o fragmento do changelog.

**afrouxamento real: não.** É um aperto de limpeza: as aberturas com `O_NOFOLLOW` (:49, :66) e a criação do temporário com `O_CREAT | O_EXCL | O_NOFOLLOW` (:71) ficam iguais; o PR só acrescenta, no erro da escrita ou da troca, o `unlink` do temporário e o `raise` do mesmo erro.

Gatilhos: hook (hooks/medir-maquina.py, PostToolUse de toda ferramenta, sensível da catraca), especificação de mutante (R-QA).

## O que foi conferido
- **O unlink só apaga o próprio .tmp.** O `os.open` de :71 fica antes do `try` (:72): se a criação falha (nome já existente, link no lugar), nada é apagado; o `except` só roda depois de este processo ter criado `tmp` com `O_EXCL`. O nome apagado é o mesmo `f"{caminho}.{os.getpid()}.tmp"` de :70, nunca `caminho` nem outro arquivo da pasta. `os.unlink` remove a entrada do diretório e não segue link: um link posto no lugar do `.tmp` entre a criação e o `unlink` some, o alvo fica intacto (sonda S1 abaixo). Quem troca o `.tmp` em `~/.forge-contrib` já é o mesmo usuário, sem fronteira de privilégio.
- **Troca parcial.** `os.replace` é atômico: ou o nome muda (sem exceção, sem `unlink`) ou não muda (o `.tmp` segue lá e é apagado). Erro do `close` no `with` de :73 também é `OSError` e cai no mesmo ramo, antes da troca.
- **Saída e código de saída inalterados.** O `raise` (:78) leva o erro a `anotar` e daí ao `except Exception: pass` de :106; se o próprio `unlink` falhar, o erro encadeado também é `Exception` e morre lá. `sys.exit(0)` (:108) segue incondicional. O teste de subprocesso confere `(0, "", "")` e nenhum `.tmp` (tests/test_hook_medir_maquina_relogio.py:101-117); o de módulo confere a propagação e o arquivo de medidas intacto (:119-125).
- **Mutantes.** As três trocas da especificação cobrem o tipo do `except`, o `unlink` e o `raise`; job `mutação (specs do diff)` verde no head.

## Achados

## Sondas

## Detalhe dos achados
Sem achado. Sondas locais (nenhuma prova bloqueante, por isso fora do bloco), com `aparar` carregado do head e `os.replace` ou a escrita trocados por `mock`:
- S1: `os.replace` que apaga o `.tmp`, põe no lugar um link para um arquivo vítima e levanta `OSError` · espera: vítima intacta, link removido, erro propagado · obtido: vítima com o conteúdo original, nenhum `.tmp` nem link, `OSError` propagado.
- S2: escrita que levanta `OSError` de disco cheio · espera: nenhum `.tmp`, arquivo de medidas intacto · obtido: nenhum `.tmp`, tamanho original.
- S3: `.tmp` de mesmo nome já existente (de outro dono) · espera: `FileExistsError` antes do `try`, o arquivo alheio fica · obtido: `FileExistsError`, conteúdo alheio intacto.

## Riscos aceitos e ferramentas
Nenhum risco aceito.
- ci: `gh pr checks 1596` no head 321a4749 (run 50408585941): bateria (pareceres, passos, python 3.14, suíte verde, verificações longas), catraca e catraca (conferência), instalação 3.14, mutação (lista das specs e specs do diff), suíte 3.12 partes 1 a 10, teto de pulados e árvore já provada em `pass`; os `skipping` são os jobs de push na develop e a cobertura informativa; pendente só `bateria (espera parecer)`.
- Rodados aqui, um por vez: `tests.test_hook_medir_maquina_relogio` (4 testes, OK) e `tests.test_hook_medir_maquina` (14 testes, OK).
- Ferramentas: leitura do código e do diff, sondas locais com a biblioteca padrão; nenhuma varredura externa.
