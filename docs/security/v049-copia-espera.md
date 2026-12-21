---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-copia-espera
commit: 5807fe2cfedfd059a218743635b31c1dea821e15
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-21
---
# Review de segurança: v049 (E1.3203, PR 1639, P1 das cópias leves: a instalação própria vai à espera)

Escopo: `bin/forge-copia` (`componentes`, `chave_de`, `locais_no_texto`, `registro_valido`, `gravar`, `completa`, `para_espera`, chamada em `instalar`), `tests/test_forge_copia_deps.py`, as specs `tests/mutantes/v049-copia-espera*.json` e `v049-copia-deps-modelo-4/-5.json`, `changelog.d/v049-copia-espera.md`, contra o desenho (seção 3, linha P1; seção 4, P4.1 e C7-cond-1/2/3) e os ataques P1.1 a P1.7.

## Gatilhos
Gatilhos: controle do Forge (classe C), escrita em pasta compartilhada entre cópias (`deps-espera`), link simbólico e corrida no sistema de arquivos.

## Ataques P1.x fechados (evidência e teste)
- P1.1 (manifesto antes de a cópia voltar): `bin/forge-copia:585`, antes do registro em `:588-589`; teste `test_sem_modelo_a_propria_vai_a_espera_completa_antes_de_voltar` (`tests/test_forge_copia_deps.py:349`). As variantes a-h são do P2b.
- P1.2 e P4.1 (nome pelo pid): nome `<chave>-<16 hex>` de `secrets.token_hex(8)` em `:561`, nenhum `getpid`; teste `:375` com `os.getpid` fixo dá dois nomes.
- P1.3 (espera pela metade): registro por último, `.novo` e rename no fd da espera (`:588-589`); `completa` só conta pasta com `registro.json` regular, sem seguir link (`:546-553`); teste `:375` (morte antes do rename).
- P1.4 (link): `deps-espera` aberta com `SEM_LINK` (`:573`), a espera criada por `mkdir` no fd e aberta com `SEM_LINK` (`:576-578`), inode conferido depois do clone (`:582-584`), limpeza por `rmtree(dir_fd=)` que não segue link (`:596`); testes `:389` (link para pasta marcador, que fica vazia) e `:423` (modos `troca` e `espera`: pasta das dependências e espera trocadas durante o clone).
- P1.5 (disco e uma espera por chave): modelo ou âncora existentes, `LIMIAR_DISCO` e espera completa recusam (`:566-574`); testes `:367` e `:396`. Ver A1 para a corrida.
- P1.6 e C7-cond-2 (esquema fechado): `registro_valido` (`:532-537`) com as 4 chaves, regex ASCII e `lockfile` em `detecta`; o `config` saiu do registro, como manda a C7-cond-1 do desenho (os nomes vêm de `modelo["config"]` da vigente, já validados por `modelo_valido`, `:333-336`, sem barra); teste `:410`, um caso por campo e o legítimo de 64 hex.
- P1.7 (falha não segura a cópia): `except OSError` só avisa (`:592-602`), `instalar` devolve 0; testes `:423` (sem reflink, clone morto, trocas; stack sem `modelo` não cria espera) e `:396` (chave com modelo).
- C7-cond-1 (pasta e nome do lockfile na chave): `componentes` e `chave_de` (`:393-417`); teste `:440`. C7-cond-3 (contagem só por texto): `locais_no_texto` (`:368-381`); teste `:455`.
- Caminho fora da área: a espera fica em `<pasta das cópias>/../deps-espera`, derivada do caminho real da cópia, que `destino_dentro` (`:209`) restringe à pasta liberada; os nomes gravados no fd da espera (lockfile de `detecta`, sem barra, e config de `modelo_valido`) não saem dela, e `gravar` usa `O_EXCL|O_NOFOLLOW` (`:540-543`).
- Nenhum campo do registro vira caminho, argv ou `open` neste PR: o registro é só gravado (`:588`).

Execução: `python3 -m unittest tests.test_forge_copia_deps` na cópia do head: 38 testes, OK. Suíte inteira, e2e (instalação) e as seis specs de mutação do diff: verdes no CI do head 5807fe2c (`gh pr checks 1639`), fora `bateria (espera parecer)`, que espera este parecer.

## Achados
- A1 (recomendado) bin/forge-copia:574 · não explorável: duas cópias paralelas da mesma chave passam por `completa` antes de alguma renomear o registro (:589) e deixam duas esperas completas; sem ganho a atacante (o P2c recusa a segunda pela P2.7 e o P4 a apaga). Correção: conferir `completa` de novo antes do rename e apagar a própria.
- A2 (recomendado) bin/forge-copia:580 · não explorável: o destino do clone é o caminho `deps-espera/<nome>`, não o fd; a troca da pasta entre :573 e o clone desvia a escrita, que :582 só desfaz depois. Dentro do sandbox, mesmo privilégio; fora dele, a instalação já roda o que a cópia controla. Correção: destino por /dev/fd com pass_fds.
- A3 (recomendado) bin/forge-copia:645 · não explorável: até o P2c e o P4, nenhuma espera sai; cada chave nova guarda um clone inteiro que, apagada a cópia, ocupa os blocos e pode levar o disco ao limiar que recusa cópias novas (MP6). Não levar o P1 a uma release sem o P4, ou o `limpar` passar a conhecer `deps-espera`.

## Sondas

## Detalhe dos achados
- A1: evidência `bin/forge-copia:574` (checagem) e `:589` (marca de completa), sem trava entre as duas. Caminho de ataque: nenhum com ganho; é corrida de uso legítimo (duas cópias da mesma chave instalando ao mesmo tempo). Severidade: informativa no P1; o P2c e o P4 precisam tolerar N esperas completas da mesma chave (o desenho já prevê a recusa por `deps/<chave>` existente). O critério de parada do desenho (seção 7, "mais de uma espera completa por chave") fica cumprido só em série. Correção mínima: repetir `completa(fd, chave)` imediatamente antes do rename do registro e, se houver outra, apagar a própria (estreita a janela; fechá-la pede trava, desproporcional aqui). Esforço P. Dono: tech-lead.
- A2: evidência `bin/forge-copia:580-581` (destino por caminho) e `:582-584` (conferência de inode depois do clone). Caminho de ataque: um processo do agente troca `deps-espera` por link entre `:573` e o clone; o `cp` escreve a árvore das dependências da cópia onde o link aponta. Dentro do sandbox, o agente já escreve ali; fora dele, o `--instalar` já executa a instalação controlada pela cópia (configuração da stack e scripts do projeto), então o desvio não amplia privilégio. Severidade: baixa. Correção mínima: passar ao `cp` o destino `/dev/fd/<fe>/<pasta>` com `pass_fds=(fe,)`, como endurecimento. Esforço P. Dono: tech-lead.
- A3: evidência `bin/forge-copia:645` (toda instalação própria com chave chama `para_espera`), sem quem apague a espera antes do P4; o aviso do MP6 (`:1584-1586`) manda limpar as cópias, o que não libera `deps-espera`. Caminho de ataque: nenhum; disponibilidade por uso normal em sistema de arquivos com reflink (sem reflink, nenhuma espera nasce). Severidade: baixa. Correção mínima: manter o P1 fora de release até o P2c e o P4 estarem na develop (ordem já prevista no desenho, seção 3), ou incluir `deps-espera` no `limpar`/`varrer`. Esforço P. Dono: tech-lead (ordem da série) e Jarvis (release).

## Riscos aceitos e ferramentas
Riscos aceitos: nenhum novo; a escrita antes do manifesto segue o risco aceito da D2 do pedido (P1.1). Ferramentas: revisão estática manual e a suíte do arquivo; `gitleaks`, `semgrep`, `osv-scanner`, `zizmor` e `actionlint` ausentes no ambiente (lacuna; o diff não toca workflow nem dependência).
