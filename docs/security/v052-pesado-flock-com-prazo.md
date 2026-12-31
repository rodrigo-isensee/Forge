---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-pesado-flock-com-prazo
commit: 75540abf15a2e153bc29c9ca3fa67b6dcebd818d
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-30
---
# Review de segurança: v052 E900.1378, PR 2041 (trava interna da fila pesada com prazo)

Lido: o diff inteiro de `3b3835f68b219e62ef65f47733d45ddbf2f63188` a `75540abf15a2e153bc29c9ca3fa67b6dcebd818d` (4 arquivos; código só em `hooks/pesado.py`) e o que ele chama em `hooks/_comum.py`, `hooks/_maquina.py` e `bin/forge_semaforo.py`.

- ci: 75540abf15a2e153bc29c9ca3fa67b6dcebd818d verde

Gatilhos: controles do Forge (`hooks/pesado.py`)

afrouxamento real: não. A trava presa além do prazo passa de "o runtime encerra o hook e o comando roda sem a vez" para recusa, também na tarefa pesada comum. Ao soltar a vez, o hook desiste em 7 s em vez de ser cortado aos 10 s; o efeito é a vez continuar tomada, o lado que aperta.

## Achados

## Sondas

## Detalhe dos achados
Nenhum achado. O que foi conferido:

- **Ninguém passa sem a vez por causa do prazo.** O corpo de `as_travas` só roda com os dois flocks na mão (`hooks/pesado.py:123` a `:126`). Vencido o prazo, `sem_a_trava` termina o processo em todos os ramos: recusa no comum e SAIDA_SEM_VEZ no `--rodada`. O cliente da rodada só lê "pega" no rc 0 (`bin/forge_semaforo.py:43`). A saída não é `Exception`, então nem o `executar` nem o `principal_da_rodada` a trocam por liberação.
- **A recusa sai antes do corte do runtime.** O prazo se conta uma vez por hook (`:98`), e a fila usa o mesmo (`:580`): 240 s mais 5 s de folga, ou no máximo 270 s mais 5 s, contra os 300 s do `hooks.json` e do cliente da rodada.
- **Trava que some, é link ou não abre: igual à base.** Os arquivos se abrem com o mesmo caminho e o mesmo modo de `hook.trava` e `_maquina.trava`. Em link, os dois lados seguem o link; a que não abre levanta o mesmo erro, que o hook comum libera (ADR 0003) e a rodada lê como sem a vez; a apagada com alguém esperando deixa dois arquivos, como antes. O prazo não muda nenhum desses casos nem cria outro. Conferido por leitura, sem execução.
- **A vez que não se solta não prende a fila para sempre.** Presa a trava no Post, a vez fica gravada, mas `vez_viva` só a aceita com a sessão viva e há menos de TRAVA_S (1200 s, `:52`), e `ocupada` aplica o mesmo teto. A senha de quem é recusado na fila sai no `finally` de `esperar_na_fila`.
- **Ordem e impasse.** A ordem segue projeto e depois máquina. A trava do projeto continua presa enquanto se espera a da máquina, como antes, agora por tempo limitado.
- **Negação de serviço local.** Um processo do mesmo usuário que segure a trava faz a tarefa pesada ser recusada. É o resultado que o dono escolheu (decisão de 30/12, item 10) e não dá acesso a nada.
- **Mensagem.** O caminho sai sem caractere de controle (`sem_a_trava`), e o aviso ao soltar vai em JSON.

Teste do diff, rodado nesta cópia: `tests/test_pesado_fila.py`, 20 testes, todos passaram. Suíte e mutação: as do CI.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff, `gh pr checks` e o teste acima. Lacuna: a sonda que compararia base e head com a trava em link, sumida ou que não abre foi barrada pelo hook `conformidade` e não rodou; a conclusão desse item vem da leitura. Nenhuma varredura de segredo ou de dependência foi rodada à parte: o diff não toca dependência, workflow nem credencial.
