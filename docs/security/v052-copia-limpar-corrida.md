---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-copia-limpar-corrida
commit: aaaa266afb3df627f79b716737cd887124632d15
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-29
---
# Review de segurança: v052, limpeza do clone por troca de nome (PR 1949, E900.741)

**Veredito: aprovado, sem achados.** Nos casos ensaiados, o que foi escrito no clone entre a conferência e a troca de nome não se perde, e nada fora da pasta da cópia é apagado.

- ci: aaaa266afb3df627f79b716737cd887124632d15 verde
- afrouxamento real: não. O clone ganha uma conferência que não tinha, a do origin passa a valer para toda cópia do `limpar`, e nenhuma trava sai (motivo na seção "Afrouxamento").

## Gatilhos
Gatilhos: controle do Forge em caminho protegido da catraca (`bin/forge-copia`).

## Achados

## Sondas

## O que foi conferido
Linhas de `bin/forge-copia` no head revisado. "Sonda" é ensaio descartável desta revisão, em cópia fictícia; "teste" é de `tests/test_copia_limpar_corrida.py`.

| Ponto | Evidência | Resultado | Prova |
|---|---|---|---|
| Troca de nome | `:1842`, pelos descritores das duas pastas, sem seguir link | o que se move é a entrada da pasta, nunca o alvo de um link | sonda |
| A pasta movida é a conferida | `:1844`, dispositivo e inode | nome trocado por link ou por outra pasta: volta ao nome, sai 1 | sonda |
| Segunda conferência | `:1851`, `mudou_no_lixo` (`:1800`) | arquivo, commit, stash, tag, branch, config ou origin mudados: a cópia volta | teste e sonda |
| Clone em `--detach` | mesma conferência, com a branch vazia | limpo sai; com commit novo ou posto numa branch, fica | teste e sonda |
| Nome ocupado na volta | `voltar` (`:2193`) | por pasta com conteúdo, arquivo ou link: a cópia volta com a época no nome, e o que ocupou o nome fica intacto | sonda |
| Nome ocupado no `.lixo/` | `:1842` | a troca falha, sai 1; a cópia e a pasta que já estava lá ficam | sonda |
| `.lixo/` que é link | `abrir_pasta` (`:2175`) | recusa, sai 1; a cópia e o alvo ficam | sonda |
| Pasta das cópias trocada no meio | `:1851` e a volta pelos descritores | a cópia volta para a pasta de onde saiu; a pasta nova fica intacta | sonda |
| Origin diferente, ausente ou ilegível | `outro_origin` (`:1704`), antes e depois da troca | a cópia fica, sai 2 antes e 1 depois; de fora de um repositório também | teste e sonda |
| Link para fora dentro da cópia | remoção pelo descritor | sai o link; o alvo fica intacto | sonda |
| Worktree | `tirar_worktree` (`:1815`) | com escrita, volta e a administração fica; limpa, sai com a administração dela, e só ela | teste e sonda |

## Afrouxamento
- Antes, o clone era removido no lugar, sem nova conferência. Agora passa pela mesma troca de nome, conferência de inode e reconferência que a worktree já tinha.
- A conferência do origin saiu de `fora_do_fechamento`, que só valia para o clone em `--detach`, e foi para `avaliar`, que vale para toda cópia do `limpar`. O clone em `--detach` continua coberto.
- `commits=False` segue sem efeito no clone: o commit fora da origem conta na reconferência (teste do commit feito na janela).
- Na remoção que falha, a cópia já conferida fica no `.lixo/` com a marca, e a mensagem diz onde. É o que a worktree já fazia.
- Testes que já existiam: dois passam a rodar na pasta da origem fictícia, o da remoção que falha confere a sobra no lugar novo, e o da worktree ligada ficou mais exigente. As specs de mutação alteradas seguem as linhas que mudaram e provam as mesmas guardas.
- `tests/config.json`, `docs/regras/` e `hooks/` não mudam.

## Limites
- Testes rodados aqui, OK: `tests/test_copia_limpar_corrida.py` (9), `tests/test_forge_copia.py` (178) e `tests/test_forge_copia_varrer.py` (135). Sondas: 15, OK.
- A suíte e a mutação são as do CI do head: verdes; só a bateria final espera os pareceres.
- Os limites que o corpo do PR declara são de outro corte e não entram neste veredito.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Leitura do código, testes do repositório e sondas em pasta temporária; nenhuma limpeza rodou em cópia real. Varredura de segredos local não rodou; o diff não traz credencial, por leitura.
