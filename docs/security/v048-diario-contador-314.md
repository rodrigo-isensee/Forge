---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-diario-contador-314
commit: fcf9776e95140ec2044cff3ac2f287b3e91e8a07
parecer: aprovado
revisor: forge:security-engineer
data: 2026-11-29
---
# Review de segurança: v048 (E14.516, PR #1030, DIARIO-VERMELHO parte 1, 1ª rodada)

1ª rodada no head `fcf9776e`, base `develop` (`ec7f8cf3`). Diff: `tests/apoio_volta_unica.py` (+4/-1, o `sitecustomize` do contador), um teste novo em `tests/test_hooks_volta_corpus.py`, os mutantes D1 e D2 e o fragmento do changelog.

- ci: fcf9776e95140ec2044cff3ac2f287b3e91e8a07 verde

## Gatilhos
Gatilhos: contador de custo dos hooks no corpus (instrumentação de teste de controle), filtro de evento de auditoria pelo caminho do código que chama.

## Achados
- A1 (recomendado) tests/apoio_volta_unica.py:154 · a exclusão do os.posix_spawn vale para toda a árvore da biblioteca padrão, que inclui o site-packages quando ele fica no mesmo prefixo (layout do CI); basta comparar com o arquivo exato `_biblioteca + "subprocess.py"`, sem import novo

## Sondas

## Detalhe dos achados

**O que o PR faz e por que não esconde subprocesso do hook hoje.** `tests/apoio_volta_unica.py:154` ignora o evento `os.posix_spawn` quando o quadro que o dispara (`sys._getframe(1)`, o código Python que chamou a função C) está na pasta de `os.__file__`. Na biblioteca padrão, o único chamador de `os.posix_spawn` é `subprocess.py`, conferido por busca no 3.12 local. Esse caminho já soltou o evento `subprocess.Popen`, que segue contado em `:156`. O `os.posix_spawn` chamado direto pelo código do hook (no repositório, fora do prefixo) segue contado. O teste novo prova as duas coisas e confere, pelo próprio processo, que os dois `posix_spawn` aconteceram (`stdout == "2"`). Assim o teste não passa à toa num interpretador que não use `posix_spawn`. O caminho já é o mesmo do `_sono` (`:159`).

**A1, o site-packages no mesmo prefixo (o ponto que o autor apontou).** A comparação é por prefixo de pasta. Num interpretador em que o site-packages fica dentro da pasta da biblioteca padrão (o layout padrão de uma instalação própria e o do interpretador do CI, `<prefixo>/lib/python3.X/site-packages`), um `os.posix_spawn` vindo de pacote de terceiro some da contagem. Sonda local (não prova bloqueante): código compilado com o nome `<biblioteca>/site-packages/pacote.py` chama `os.posix_spawn` sob o contador e o registro dá `subprocessos = 0`. No interpretador do sistema local o site-packages fica fora do prefixo (`dist-packages`) e o efeito não aparece. Caminho de ataque: nenhum externo. É ponto cego de medição. Um hook que passasse a importar pacote de terceiro que abre filho por `posix_spawn` não teria esse custo cobrado pelo teto do corpus. Hoje nenhum hook importa nada de fora da biblioteca padrão ou do próprio repositório (conferido nos imports de `hooks/`), então o efeito é nulo. Severidade: baixa. Correção mínima: em `:154`, trocar `.startswith(_biblioteca)` por `== _biblioteca + "subprocess.py"`. Conferi no 3.12 que o `co_filename` do quadro que chama `posix_spawn` é exatamente esse caminho. Não precisa de import novo no `sitecustomize`. O mutante D1 continua valendo e o D2 continua morrendo. Esforço: P. Dono: o autor do PR. O `_sono` (`:159`) tem o mesmo prefixo, mas ele existia antes deste PR e fica fora do escopo. Se o autor quiser, entra na mesma troca ou vira cartão.

**Testes e mutação, refeitos por mim.** `ContadorDeTrabalhoDoCorpus` (14 testes) passa no 3.12 local. `bin/forge-mutante tests/mutantes/v048-diario-contador-314.json` no `fcf9776e`: D1 e D2 morreram (`:154`). Em produção não há `sitecustomize` nem variável do contador (`:130-133`). Nada da decisão dos hooks muda.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas usadas: leitura do diff, a sonda local do prefixo, os testes da classe e a mutação. Não estão no PATH: `gitleaks`, Semgrep CE, `osv-scanner`, `zizmor` e `actionlint`. Fica como lacuna. O diff não traz dependência, workflow nem segredo.
