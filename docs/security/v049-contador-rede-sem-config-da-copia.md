---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-contador-rede-sem-config-da-copia
commit: f1ccc11269bc64be1acaa6f968f2fa27e8aaf6c4
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-28
---
# Review de segurança: leitura de rede do contador (PR 1891, E1.4208)

**Aprovado, sem achado bloqueante nem recomendação neste diff.** No git 2.53.0, o ssh e a credencial vêm da configuração do usuário, não da cópia, e os ganchos por pasta não rodam. O escopo é esse: o PR não promete que toda a configuração da cópia deixou de valer (ver Limites).

## Gatilhos
Gatilhos: segredos e configuração (credencial do usuário na leitura do `origin`).

## Achados

## Sondas

## O que foi conferido
| Ponto | Evidência | Resultado |
|---|---|---|
| `ls-remote` e `fetch` com a rede do usuário | `bin/forge-contador:47-63`, casos T1 a T7 de `ConfigDaCopia` | nenhum programa da cópia rodou |
| Conferência do commit sem transporte | `bin/forge-contador:64-65` e `:81-82`, `test_conferir_se_o_commit_existe_nao_busca_na_rede` | não busca na rede |
| Cópia parcial | `bin/forge-contador:64-67`, `test_copia_parcial_nao_busca_pelo_programa_da_copia` | busca com a rede do usuário ou falha fechada |
| Versão que não se lê | `bin/forge-contador:133-139` | erro com código 2, sem estimar pela marca |
| Uso legítimo | casos L1 a L4 | ssh, credencial, certificado e apelido de URL do usuário seguem valendo |

Sondas próprias, com programa inerte e servidor local, rodadas na base e no head:

- Configuração vinda do escopo de worktree e de arquivo incluído, credencial presa a uma URL, nome de chave com byte fora do UTF-8 e apelido no lugar do transporte: o programa da cópia roda na base e não roda no head.
- Segundo remoto na cópia parcial, com programa próprio: não rodou em nenhuma das duas. No head, a leitura para com o erro claro.

A mensagem de erro cita só o nome da chave trocada, nunca o valor.

afrouxamento real: não. A mudança só restringe o que a cópia decide. As restrições de protocolo e de busca herdadas de quem chama seguem valendo (`test_restricao_do_ambiente_de_quem_chama_segue_valendo`). As duas specs antigas de mutantes só acompanham o trecho novo e guardam o mesmo comportamento, e os dois testes com git falso afirmam o mesmo que antes.

## Riscos aceitos e ferramentas
Nenhum risco aceito neste parecer.

Limites:
- Parte da configuração da cópia fora do escopo deste PR segue como estava antes dele. O PR não a piora, e ela foi comunicada à coordenação do pedido.
- As sondas rodaram só no git 2.53.0. Em versões mais novas, a proteção contra ganchos não foi sondada aqui.
- Não houve teste com servidor externo.
- Sem varredura de segredo própria: o `gitleaks` não está no PATH.

Testes: `tests/test_forge_contador.py` passa aqui (92 testes). A suíte (10 partes) e a mutação das quatro specs do diff são as do CI, verdes no head.

- ci: f1ccc11269bc64be1acaa6f968f2fa27e8aaf6c4 verde
