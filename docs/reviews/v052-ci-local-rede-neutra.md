---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-ci-local-rede-neutra
commit: 96d47285c49020382ebb03d837286e0e6ca8eecb
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-30
---
# Review: v052, etapa E900.1090 (PR 1998, volta 1)

Delta lido: `3f50e04f856647c4de7fedc2676f2d933966bab6..96d47285c49020382ebb03d837286e0e6ca8eecb`, pelo `forge-check parecer delta`: `scripts/ci-local`, a terceira spec de mutantes e `tests/test_ci_local_rede_neutra.py`. O parecer anterior vale para o resto.

## Parecer
Aprovado, sem achado novo. O A1 do parecer anterior está fechado.

afrouxamento real: não. O delta só tira da cópia o poder de mudar o que é conferido. Nenhuma recusa saiu: PR de fork, `--publicar`, endereço trocado, filtro, base que não chega e falta de ponto comum seguem no script.

**O A1, a base que anda depois da leitura.** O caso novo põe a develop do remoto à frente do commit informado, confere que a cópia recebeu a nova e que a conferência segue com a informada, no caminho comum e no `--publicar`. O mutante dele troca a guarda por "a base do remoto tem de ser igual à informada", que é a mudança que o achado temia.

**O estado local da cópia.** Commit trocado, histórico enxertado, índice de commits e seleção de arquivos deixam de valer no git do script, num ponto só (a função `git`). As opções entram ao lado das que `git_da_copia` já põe, sem tirar nenhuma. Nos passos valem só as variáveis dos objetos, e o `env:` do passo continua vencendo. O aviso que o git escreveria no stderr é calado por uma chave de conselho, e o teste compara a saída inteira.

**O nome da base no endereço.** Codificado, com a barra mantida; o teste cobre barra, cerquilha e porcentagem.

**Os mutantes da terceira spec.** Os oito exercitam o conserto: um por variável, por opção, pelo ambiente dos passos (sem ele e sem calar o aviso), pela codificação e pela guarda da base. Nos casos de commit, histórico e índice, o teste antes prova que o git comum se engana na cópia; no da seleção, que o git comum não grava o arquivo.

**Tamanho.** Mudança pequena no script e um comportamento só, dentro do teto.

**Provas**
- `python3 -m unittest -q tests.test_ci_local_rede_neutra`: 22 testes, OK.
- O mesmo módulo com as variáveis que o script agora dá aos passos: 22 testes, OK. A conferência local deste repositório não quebra o próprio teste.
- As três specs do diff passaram na mutação do CI deste head; suíte, instalação e catraca verdes. Pendente só o check que espera o parecer.
- Não rodado aqui: a mutação local (máquina carregada) e a conferência local sobre um PR de verdade.

- ci: 96d47285c49020382ebb03d837286e0e6ca8eecb verde
